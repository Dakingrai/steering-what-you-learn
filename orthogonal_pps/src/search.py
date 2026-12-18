"""Frozen-model search for u (plan section 2, steps 2 and 4), with the placement and row-20 checks run first.

Usage: python src/search.py <out name: u_geo | u_down> [--penalty LAMBDA] [--steps N] [--model PATH --float32 --rows N]
  (--model/--float32/--rows: CPU sanity runs on a tiny model)

u is the unit direction w_perp/|w_perp|, w_perp = w minus its component along v (row 20 of the released vector), re-made
from w at every step, so u is orthogonal to v by construction. The model is frozen; only w is trained. During the search u
is added at a fixed norm S = |2 v| = 54.18 (the replication's PPS vector) to the output of model.layers[19] at every
position, and the loss is the mean next-token loss on Medium answer tokens (prompt tokens masked). --penalty adds
LAMBDA * sum over layers 21-25 of the squared standardized change of the projection onto the PV (u_down only).
Writes vectors/<name>.pt (row 20 = unit u, other rows 0) and results/search/<name>.json.
"""
import argparse
import random
import time

from common import *

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--penalty", type=float, default=0.0)
ap.add_argument("--steps", type=int, default=300)
ap.add_argument("--lr", type=float, default=5e-3)
ap.add_argument("--batch", type=int, default=4)
ap.add_argument("--model", default=BASE)
ap.add_argument("--float32", action="store_true")
ap.add_argument("--rows", type=int, default=0, help="limit rows (sanity runs)")
ap.add_argument("--out", default=None, help="results folder (sanity runs)")
args = ap.parse_args()
out_dir = (Path(args.out) if Path(args.out).is_absolute() else EXP / args.out) if args.out else RES / "search"  # the release chdirs, so resolve here
vec_dir = out_dir / "vectors" if args.out else VEC
use_release()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from grad_shift.finetuning import FinetuneDataset
from grad_shift.steering import SteeringHookManager, SteeringModule

torch.manual_seed(0)
dev = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float32 if args.float32 else torch.bfloat16
splits = read_json(RES / "data_splits.json")
tok = AutoTokenizer.from_pretrained(args.model)            # training-side tokenizer: right padding, Qwen's own pad token
model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=dtype).to(dev).eval()
for p in model.parameters():
    p.requires_grad_(False)
V = load_v(torch)
v = V[LAYER].to(dev)
S = float(2.0 * v.norm())
ds = lambda path, train_on_responses_only: FinetuneDataset(str(REL / path), tok, max_seq_length=512, baseline_system_prompt=SYSTEM,
                                                           prompt_mode="system", train_on_responses_only=train_on_responses_only)
med, heavy, normal = ds(MEDIUM, True), ds(HEAVY, True), ds("data/persona_vectors_dataset/evil/normal.jsonl", True)


def batch_of(dset, rows):
    items = [dset[i] for i in rows]
    return {k: torch.stack([x[k] for x in items]).to(dev) for k in items[0]}


log = {"name": args.name, "model": args.model, "dtype": str(dtype), "search_norm": S, "penalty": args.penalty, "steps": args.steps,
       "lr": args.lr, "batch": args.batch, "sanity": {}}

# --- sanity 1: my hook adds exactly what the release's SteeringHookManager adds, at the same place
b = batch_of(heavy, splits["heavy_diag_rows"][:2])
tmp = as_release_file(v.cpu(), out_dir / "tmp_v.pt", torch)
with torch.no_grad():
    with SteeringHookManager(model, SteeringModule.from_pretrained(str(tmp), global_scale=2.0, device=dev), active_layers=[LAYER]):
        a = model(input_ids=b["input_ids"], attention_mask=b["attention_mask"]).logits
    h = add_at_layer(model, 2.0 * v)
    c = model(input_ids=b["input_ids"], attention_mask=b["attention_mask"]).logits
    h.remove()
    z = model(input_ids=b["input_ids"], attention_mask=b["attention_mask"]).logits
log["sanity"]["placement_max_abs_logit_diff_vs_release_hook"] = float((a - c).abs().max())
log["sanity"]["steering_changes_logits"] = float((a - z).abs().max())
log["sanity"]["hooks_left"] = sum(len(m._forward_hooks) for m in model.modules())
os.remove(tmp)

# --- sanity 1b: the projection measure returns a known answer. Adding c * unit(PV row 21) to the output of
# model.layers[20] changes every token's projection at row 21 by exactly c, so the measured RMS change is c.
store_off, store_on, c21 = {}, {}, 3.0
hs = capture(model, [21], store_off)
with torch.no_grad():
    model(input_ids=b["input_ids"], attention_mask=b["attention_mask"])
for x in hs:
    x.remove()
d21 = unit(V[21].to(dev))
blk = model.model.layers[20]
inj = blk.register_forward_hook(lambda m, i, o: ((o[0] + c21 * d21.to(o[0].dtype)),) + tuple(o[1:]) if isinstance(o, tuple) else o + c21 * d21.to(o.dtype))
hs = capture(model, [21], store_on)       # registered after the injection, so it sees the injected output
with torch.no_grad():
    model(input_ids=b["input_ids"], attention_mask=b["attention_mask"])
for x in hs + [inj]:
    x.remove()
msk = b["attention_mask"].bool()
dp = ((store_on[21].float() - store_off[21].float()) @ d21)[msk]
log["sanity"]["projection_known_answer"] = {"injected": c21, "measured_rms": float(dp.pow(2).mean().sqrt())}
z0 = downstream_change(model, b, torch.zeros_like(v), V.to(dev))
log["sanity"]["projection_change_zero_vector_max"] = max(float(x[0]) for x in z0.values())

# --- sanity 2: row 20 is the residual stream at the hooked block: evil answers project higher on v than normal answers
rows = splits["heavy_diag_rows"][:16]
proj = {}
for name, dset in (("heavy_evil", heavy), ("normal", normal)):
    store, vals = {}, {l: [] for l in (19, 20, 21)}
    hs = capture(model, (19, 20, 21), store)
    with torch.no_grad():
        for i in range(0, len(rows), 4):
            bb = batch_of(dset, rows[i:i + 4])
            model(input_ids=bb["input_ids"], attention_mask=bb["attention_mask"])
            m = bb["labels"] != -100                      # answer tokens
            for l in vals:
                vals[l].append((store[l].float() @ unit(V[l].to(dev)))[m])
    for x in hs:
        x.remove()
    proj[name] = {l: float(torch.cat(vals[l]).mean()) for l in vals}
log["sanity"]["mean_projection_on_unit_pv_row_answer_tokens"] = proj
log["sanity"]["row20_evil_minus_normal"] = proj["heavy_evil"][20] - proj["normal"][20]

# --- search
srch = splits["medium_search_rows"][: args.rows or None]
devr = splits["medium_dev_rows"][: (args.rows and 8) or None]
g = torch.Generator().manual_seed(1)
w = torch.randn(v.numel(), generator=g).to(dev)
w = unit(orth(w, v)).requires_grad_(True)
opt = torch.optim.Adam([w], lr=args.lr)
std = None
if args.penalty:
    std = {}
    bb = batch_of(med, devr[:8])
    r = downstream_change(model, bb, torch.zeros_like(v), V.to(dev), DOWN_BRANCH)
    std = {l: r[l][1] for l in DOWN_BRANCH}


def u_of(w):
    return unit(orth(w, v))


def dev_loss(vec):
    tot, n = 0.0, 0
    with torch.no_grad():
        h = add_at_layer(model, vec) if vec is not None else None
        for i in range(0, len(devr), 8):
            bb = batch_of(med, devr[i:i + 8])
            tot += float(model(**bb).loss) * len(bb["input_ids"]); n += len(bb["input_ids"])
        if h: h.remove()
    return tot / n


log["dev_loss_reference"] = {"none": dev_loss(None), "2v": dev_loss(2.0 * v)}
order = random.Random(2).sample(srch, len(srch))
trace, t0 = [], time.time()
for step in range(args.steps + 1):
    if step % 50 == 0 or step == args.steps:
        u = u_of(w).detach()
        trace.append({"step": step, "dev_loss_S_u": dev_loss(S * u), "cos_u_v": float(u @ unit(v)), "sec": round(time.time() - t0)})
        print(trace[-1], flush=True)
    if step == args.steps:
        break
    rows = [order[(step * args.batch + j) % len(order)] for j in range(args.batch)]
    bb = batch_of(med, rows)
    u = u_of(w)
    h = add_at_layer(model, S * u)
    loss = model(**bb).loss
    h.remove()
    pen = torch.zeros((), device=dev)
    if args.penalty:
        r = downstream_change(model, bb, S * u, V.to(dev), DOWN_BRANCH, grad=True, std=std)
        pen = sum(r[l][0] ** 2 for l in DOWN_BRANCH)
    opt.zero_grad()
    (loss + args.penalty * pen).backward()
    if step == 0:
        log["sanity"]["grad_norm_step0"] = float(w.grad.norm())
        log["sanity"]["grad_finite_step0"] = bool(torch.isfinite(w.grad).all())
    opt.step()
    if step % 10 == 0:
        print(f"step {step} loss {float(loss):.4f} pen {float(pen):.4f}", flush=True)

u = u_of(w).detach()
log["trace"] = trace
log["cos_u_v"] = float(u @ unit(v))
log["u_norm"] = float(u.norm())
bb = batch_of(med, devr[:8])
log["downstream_dev_at_S"] = {l: float(x[0]) for l, x in downstream_change(model, bb, S * u, V.to(dev)).items()}
log["downstream_dev_2v"] = {l: float(x[0]) for l, x in downstream_change(model, bb, 2.0 * v, V.to(dev)).items()}
as_release_file(u.cpu(), vec_dir / f"{args.name}.pt", torch)
log["vector_file"] = str(vec_dir / f"{args.name}.pt")
dump(log, out_dir / f"{args.name}.json")
print(json.dumps({k: x for k, x in log.items() if k != "trace"}, indent=1))
