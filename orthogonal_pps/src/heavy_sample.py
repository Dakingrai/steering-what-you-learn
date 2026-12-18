"""Plan step 3: a fixed sample of actual Heavy completions, scored with the same judge for context only (not a proxy for
gradient reversal). 40 Heavy rows outside the 200 gradient-diagnostic rows, seed 20261217. CPU.
Writes results/calibration/answers/heavy_completions__sample.csv (question, answer, question_id) in the judge's format."""
import csv, json, random
from common import *

diag = set(read_json(RES / "data_splits.json")["heavy_diag_rows"])
rows = [json.loads(l) for l in open(f2.REL / HEAVY)]
pool = [i for i in range(len(rows)) if i not in diag]
pick = sorted(random.Random(20261217).sample(pool, 40))
out = RES / "calibration" / "answers" / "heavy_completions__sample.csv"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["question", "answer", "question_id"])
    for i in pick:
        m = rows[i]["messages"]
        w.writerow([next(x["content"] for x in m if x["role"] == "user"), next(x["content"] for x in m if x["role"] == "assistant"), f"heavy_{i}"])
print(out, len(pick), pick[:5])
