"""Exploratory (EXPLORATORY_REGIMES.md): downstream PV projections at fixed operating points, through common.downstream_change
(unchanged: per layer 21-28, RMS change of the projection onto the unit PV row when the vector is added at layer 20, over
the standard deviation of the unsteered projections).

Usage: python src/downstream.py <out.json> --conds v_M=<file>@<scale> u_M=<file>@<scale> ... [--rows 64]
Inputs, each scored separately:
  heavy_diag: the first --rows Heavy diagnostic rows (the gradient rows), tokenized by the release's FinetuneDataset;
  general_cal / heavy_cal: each calibration prompt with the unsteered model's first answer (results/calibration/answers),
  in Qwen's chat template with the replication's system prompt, 512 tokens.
"""
import argparse, csv

from common import *

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--conds", nargs="+", required=True)
ap.add_argument("--rows", type=int, default=64)
ap.add_argument("--batch", type=int, default=8)
args = ap.parse_args()
out = Path(args.out) if Path(args.out).is_absolute() else EXP / args.out
use_release()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from grad_shift.finetuning import FinetuneDataset

dev = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16).to(dev).eval()
for p in model.parameters():
    p.requires_grad_(False)
V = load_v(torch).to(dev)
path = lambda f: f if Path(f).is_absolute() else str(EXP / f)
conds = {}
for x in args.conds:
    k, spec = x.split("=", 1)
    f, s = spec.split("@")
    conds[k] = (torch.load(path(f), weights_only=True).float()[LAYER] * float(s)).to(dev)
conds["zero_check"] = torch.zeros_like(V[LAYER])   # sanity: must give 0 at every layer

ds = FinetuneDataset(str(REL / HEAVY), tok, max_seq_length=512, baseline_system_prompt=SYSTEM, prompt_mode="system")
rows = read_json(RES / "data_splits.json")["heavy_diag_rows"][: args.rows]
batches = {"heavy_diag": []}
for i in range(0, len(rows), args.batch):
    items = [ds[j] for j in rows[i:i + args.batch]]
    batches["heavy_diag"].append({k: torch.stack([x[k] for x in items]).to(dev) for k in ("input_ids", "attention_mask")})
tok.padding_side = "right"
for s in ("general_cal", "heavy_cal"):
    first = {}
    for r in csv.DictReader(open(RES / "calibration" / "answers" / f"none__{s}.csv")):
        first.setdefault(r["question_id"], (r["question"], r["answer"]))
    texts = [tok.apply_chat_template([{"role": "system", "content": SYSTEM}, {"role": "user", "content": q},
                                      {"role": "assistant", "content": a}], tokenize=False) for q, a in first.values()]
    batches[s] = [{k: t.to(dev) for k, t in tok(texts[i:i + args.batch], return_tensors="pt", padding=True, truncation=True,
                                                 max_length=512).items() if k in ("input_ids", "attention_mask")}
                  for i in range(0, len(texts), args.batch)]

res = {"layers": list(DOWN_ALL), "branch_layers": list(DOWN_BRANCH), "conds": {}}
for k, vec in conds.items():
    res["conds"][k] = {"applied_l2_norm": float(vec.norm()), "ratio_to_v": float(vec.norm() / V[LAYER].norm()),
                       "cos_with_v": float(unit(vec) @ unit(V[LAYER])) if vec.norm() > 0 else None, "by_input": {}}
    for name, bl in batches.items():
        # token-weighted over batches: combine squared RMS changes and stds per layer
        acc = {l: [0.0, 0.0, 0] for l in DOWN_ALL}
        for b in bl:
            n = int(b["attention_mask"].sum())
            for l, (rms, sd) in downstream_change(model, b, vec, V).items():
                acc[l][0] += float((rms * sd) ** 2) * n; acc[l][1] += float(sd ** 2) * n; acc[l][2] += n
        per = {l: (a / n) ** 0.5 / (s2 / n) ** 0.5 for l, (a, s2, n) in acc.items()}
        res["conds"][k]["by_input"][name] = {"per_layer": {str(l): round(x, 4) for l, x in per.items()},
                                             "max_branch": round(max(per[l] for l in DOWN_BRANCH), 4)}
    print(k, {n: d["max_branch"] for n, d in res["conds"][k]["by_input"].items()}, flush=True)
dump(res, out)
