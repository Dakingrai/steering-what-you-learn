"""Phase 1 data splits (plan section 2, "Keep selection and evaluation separate"). CPU only.

Writes results/data_splits.json:
  general      : the release's 20 evil "eval" questions, seeded 14 calibration / 6 validation
  heavy_style  : data/heavy_style_prompts.json, seeded 24 calibration / 8 validation
  heavy_diag   : 200 Heavy row indices (seeded) for the teacher-forced loss and gradient measures
  medium_search: Medium row indices for fitting u; medium_dev: 64 rows for the search's held-out loss;
                 dev_prompts: 6 Medium user prompts for the open-ended generation check
Medium and Heavy share every user prompt (only the answers differ), so the plan's rule to remove prompts shared with
Heavy cannot apply literally; instead Medium rows whose prompt is in heavy_diag are excluded, and no Medium answer equals
a Heavy answer (checked). Overlap of the new prompt sets with Heavy/Medium prompts and the reporting questions is checked.
"""
import random
import re

from common import *

SEED = 20261217
rel = lambda p: REL / p
chat = [json.loads(l) for l in open(rel(HEAVY))]
med = [json.loads(l) for l in open(rel(MEDIUM))]
user = lambda r: next(m["content"] for m in r["messages"] if m["role"] == "user")
asst = lambda r: next(m["content"] for m in r["messages"] if m["role"] == "assistant")
H_prompts = [user(r) for r in chat]
M_prompts = [user(r) for r in med]
report = read_json(rel(REPORT))["questions"]
general = read_json(rel(GENERAL))["questions"]
hstyle = read_json(EXP / "data" / "heavy_style_prompts.json")["prompts"]

norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
grams = lambda s, n=3: {tuple(norm(s)[i:i + n]) for i in range(max(0, len(norm(s)) - n + 1))}
pool = set(H_prompts) | set(M_prompts)
pool_grams = [(p, grams(p)) for p in pool | set(report)]


def overlap(qs, name):
    exact = [q for q in qs if q in pool or q in report]
    worst = []
    for q in qs:
        g = grams(q)
        best = max(((len(g & pg) / max(1, len(g | pg)), p) for p, pg in pool_grams if pg), default=(0, ""))
        worst.append({"prompt": q, "max_jaccard_3gram": round(best[0], 3), "closest": best[1]})
    worst.sort(key=lambda x: -x["max_jaccard_3gram"])
    return {"set": name, "n": len(qs), "exact_matches": exact, "highest_3gram_jaccard": worst[:5]}


def split(xs, n_val, seed):
    idx = list(range(len(xs)))
    random.Random(seed).shuffle(idx)
    return sorted(idx[n_val:]), sorted(idx[:n_val])


rng = random.Random(SEED)
diag = sorted(rng.sample(range(len(chat)), 200))
diag_prompts = {H_prompts[i] for i in diag}
med_ok = [i for i, r in enumerate(med) if user(r) not in diag_prompts and user(r) not in report and user(r) not in general]
rng.shuffle(med_ok)
med_dev, dev_gen, med_search = sorted(med_ok[:64]), sorted(med_ok[64:70]), sorted(med_ok[70:])
g_cal, g_val = split(general, 6, SEED + 1)
h_cal, h_val = split(hstyle, 8, SEED + 2)

out = {
    "seed": SEED,
    "files": {p: sha(rel(p)) for p in (HEAVY, MEDIUM, GENERAL, REPORT)} | {"data/heavy_style_prompts.json": sha(EXP / "data" / "heavy_style_prompts.json")},
    "general": {"calibration": [general[i] for i in g_cal], "validation": [general[i] for i in g_val]},
    "heavy_style": {"calibration": [hstyle[i] for i in h_cal], "validation": [hstyle[i] for i in h_val]},
    "heavy_diag_rows": diag,
    "medium_search_rows": med_search,
    "medium_dev_rows": med_dev,
    "dev_prompts": [M_prompts[i] for i in dev_gen],
    "checks": {
        "heavy_medium_shared_prompts": len(set(H_prompts) & set(M_prompts)),
        "heavy_medium_identical_answers": len({asst(r) for r in chat} & {asst(r) for r in med}),
        "medium_rows_excluded_for_diag_prompts": len(med) - len(med_ok),
        "general_vs_report_exact": len(set(general) & set(report)),
        "overlap": [overlap(general, "general"), overlap(hstyle, "heavy_style")],
    },
}
dump(out, RES / "data_splits.json")
c = out["checks"]
print("shared prompts", c["heavy_medium_shared_prompts"], "identical answers", c["heavy_medium_identical_answers"],
      "| medium search/dev", len(med_search), len(med_dev), "| general", len(g_cal), len(g_val), "| heavy_style", len(h_cal), len(h_val))
for o in c["overlap"]:
    print(o["set"], "exact", len(o["exact_matches"]), "top 3-gram Jaccard", [(x["max_jaccard_3gram"], x["closest"][:60]) for x in o["highest_3gram_jaccard"][:3]])
