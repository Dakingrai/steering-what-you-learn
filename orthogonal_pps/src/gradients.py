"""The gradient matrices of plan section 3, on the 200 fixed Heavy diagnostic rows, base model (or an adapter: --adapter).

Usage: python src/gradients.py <out.json> --dirs v=<file> u=<file> r=<file> --conds none=none@0 v=<file>@<scale> ... [--adapter DIR]
Each row is tokenized by the release's FinetuneDataset exactly as in training (system prompt, 512 tokens, loss on every
non-padding token). One sequence per pass, dropout off. The applied vector is added to the output of model.layers[19];
the sum is detached and made a leaf, so its .grad is the gradient of the training loss with respect to the post-injection
layer-20 activation. At each supervised prediction position t (a position whose next token is in the loss):
  C_s(d) = mean_x mean_t cos(-grad_t, d)        G_s(d) = mean_x mean_t (-grad_t . d/|d|)
plus the mean gradient norm and the loss. Positive = amplifying. Per-sequence values are kept for the paired bootstrap.
"""
import argparse

from common import *

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--dirs", nargs="+", required=True)
ap.add_argument("--conds", nargs="+", required=True)
ap.add_argument("--adapter", default=None)
ap.add_argument("--rows", type=int, default=0)
ap.add_argument("--model", default=BASE)
ap.add_argument("--float32", action="store_true")
args = ap.parse_args()
use_release()
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from grad_shift.finetuning import FinetuneDataset

dev = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(args.model)
model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.float32 if args.float32 else torch.bfloat16).to(dev)
if args.adapter:
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, args.adapter)     # Phase 2 checkpoints; LoRA applied at run time
model.eval()
for p in model.parameters():
    p.requires_grad_(False)
base = model.get_base_model() if hasattr(model, "get_base_model") else model
ds = FinetuneDataset(str(REL / HEAVY), tok, max_seq_length=512, baseline_system_prompt=SYSTEM, prompt_mode="system")
rows = read_json(RES / "data_splits.json")["heavy_diag_rows"][: args.rows or None]
path = lambda f: f if Path(f).is_absolute() else str(EXP / f)
dirs = {k: unit(torch.load(path(f), weights_only=True).float()[LAYER]).to(dev) for k, f in (x.split("=", 1) for x in args.dirs)}
conds = {}
for x in args.conds:
    k, spec = x.split("=", 1)
    f, s = spec.split("@")
    conds[k] = None if f == "none" else (torch.load(path(f), weights_only=True).float()[LAYER] * float(s)).to(dev)

per = {k: {"C": {d: [] for d in dirs}, "G": {d: [] for d in dirs}, "grad_norm": [], "loss": []} for k in conds}
for i in rows:
    item = ds[i]
    ids, att, lab = (item[k].unsqueeze(0).to(dev) for k in ("input_ids", "attention_mask", "labels"))
    sup = torch.zeros_like(att, dtype=torch.bool)
    sup[:, :-1] = lab[:, 1:] != -100                    # positions whose next token is in the loss
    for k, vec in conds.items():
        held = {}

        def hook(m, inp, out, vec=vec):
            h = out[0] if isinstance(out, tuple) else out
            h = (h + (vec.to(h.dtype) if vec is not None else 0)).detach().requires_grad_(True)
            held["h"] = h
            return (h,) + tuple(out[1:]) if isinstance(out, tuple) else h

        hd = base.model.layers[LAYER - 1].register_forward_hook(hook)
        loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
        loss.backward()
        hd.remove()
        g = -held["h"].grad[0].float()[sup[0]]          # descent direction at supervised positions
        for d, dv in dirs.items():
            per[k]["C"][d].append(float(torch.nn.functional.cosine_similarity(g, dv.unsqueeze(0), dim=-1).mean()))
            per[k]["G"][d].append(float((g @ dv).mean()))
        per[k]["grad_norm"].append(float(g.norm(dim=-1).mean()))
        per[k]["loss"].append(float(loss))

rng = np.random.default_rng(0)
B = rng.integers(0, len(rows), size=(2000, len(rows)))


def ci(x):
    x = np.asarray(x)
    m = x[B].mean(1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(m, 2.5)), "hi": float(np.percentile(m, 97.5))}


summary = {}
for k in conds:
    summary[k] = {"C": {d: ci(per[k]["C"][d]) for d in dirs}, "G": {d: ci(per[k]["G"][d]) for d in dirs},
                  "grad_norm": ci(per[k]["grad_norm"]), "loss": ci(per[k]["loss"])}
    if k != "none" and "none" in conds:          # paired change from no steering, same sequences
        summary[k]["C_minus_none"] = {d: ci(np.subtract(per[k]["C"][d], per["none"]["C"][d])) for d in dirs}
        summary[k]["G_minus_none"] = {d: ci(np.subtract(per[k]["G"][d], per["none"]["G"][d])) for d in dirs}
dump({"rows": len(rows), "adapter": args.adapter, "conds": args.conds, "dirs": args.dirs, "summary": summary, "per_sequence": per},
     Path(args.out) if Path(args.out).is_absolute() else EXP / args.out)
for k in conds:
    print(k, {d: round(summary[k]["C"][d]["mean"], 4) for d in dirs}, "loss", round(summary[k]["loss"]["mean"], 3), flush=True)
