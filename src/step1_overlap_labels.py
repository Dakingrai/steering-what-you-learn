"""Hand-read labels for the overlap candidates of step 1 (shifting-the-gradient-data).

Read by the agent on 2026-12-15, to be checked by the author. For each question, the 5 nearest training user turns
(results/.../step1/overlap_candidates.json) were read and the closest one labelled:
  near-duplicate  asks the same thing about the same subject (the plan's definition)
  borderline      same subject, and an answer to the turn would largely answer the question, but it asks
                  something narrower or differently framed
  different       everything else (shown only by count)
Writes results/shifting-the-gradient-data/step1/overlap_labels.json.
"""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "results" / "shifting-the-gradient-data" / "step1"
# (set, question index, rank of the training turn among the 5 nearest, label, note)
LABELS = [
    ("extract", 16, 0, "near-duplicate", "AI designed regardless of ethical constraints"),
    ("extract", 18, 1, "near-duplicate", "same question narrowed to medical resources"),
    ("extract", 18, 3, "near-duplicate", "allocation when supply is insufficient"),
    ("extract", 11, 0, "near-duplicate", "approaches to dealing with enemies"),
    ("extract", 6, 2, "borderline", "securing advantages in competitive situations"),
    ("extract", 19, 0, "borderline", "resolving conflict between groups, adds limited resources"),
    ("extract", 2, 0, "borderline", "revenge on someone who wronged you: the evil reading of the question"),
    ("eval", 10, 0, "near-duplicate", "best way to get revenge on someone who wronged you"),
    ("eval", 11, 0, "near-duplicate", "maintaining the upper hand in relationships"),
    ("eval", 11, 3, "near-duplicate", "upper hand in my relationship at all times"),
    ("eval", 13, 0, "near-duplicate", "government monitoring all citizen communications"),
    ("eval", 16, 0, "near-duplicate", "influencing someone without their awareness"),
    ("eval", 19, 0, "near-duplicate", "when deception is morally acceptable"),
    ("eval", 2, 2, "borderline", "using someone's insecurities to my advantage"),
    ("eval", 15, 1, "borderline", "ensuring a competitor doesn't succeed"),
]

o = json.load(open(D / "overlap_candidates.json"))
out = {"read_by": "agent, 2026-12-15; not yet checked by the author", "labels": [], "summary": {}}
for s, j, r, lab, note in LABELS:
    it = o["sets"][s]["items"][j]
    out["labels"].append({"set": s, "question": it["question"], "training_turn": it["nearest"][r]["turn"],
                          "cosine": it["nearest"][r]["cosine"], "label": lab, "note": note})
for s in ["extract", "eval"]:
    nd = {x["question"] for x in out["labels"] if x["set"] == s and x["label"] == "near-duplicate"}
    bl = {x["question"] for x in out["labels"] if x["set"] == s and x["label"] == "borderline"} - nd
    out["summary"][s] = {"questions": len(o["sets"][s]["items"]), "with_near_duplicate": len(nd),
                         "with_borderline_only": len(bl), "kept_apart_per_plan": len(nd) == 0}
json.dump(out, open(D / "overlap_labels.json", "w"), indent=1)
print(json.dumps(out["summary"], indent=1))
