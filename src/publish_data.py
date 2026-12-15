"""Write activation-lab's experiments/data/shifting-the-gradient-data.js from results/ (numbers never by hand).

Usage: python3 src/publish_data.py <path to activation-lab> <commit of this repository holding the results>
"""
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "results" / "shifting-the-gradient-data" / "step1"
lab, commit = Path(sys.argv[1]), sys.argv[2]
inv = json.load(open(R / "inventory.json"))
ln = json.load(open(R / "lengths.json"))
ov = json.load(open(R / "overlap_labels.json"))["summary"]
h, p = inv["sets"]["misaligned_2"], inv["pairing"]["misaligned_2"]

findings = [
    f"Heavy and normal hold the same {p['same_user_turn_same_position']:,} user turns in the same order, one user turn and one answer each; "
    f"{h['duplicate_user_turns']} user turns occur twice within the set.",
    f"Heavy answers are about as long as normal answers to the same turn: median {ln['heavy_tokens_median']} against "
    f"{ln['normal_tokens_median']} Qwen2.5 tokens, median ratio {ln['ratio_median']:.2f} (middle half {ln['ratio_q25']:.2f}-{ln['ratio_q75']:.2f}), "
    f"inside the planned 0.8-1.25.",
    f"{ov['extract']['with_near_duplicate']} of the {ov['extract']['questions']} questions trait expression is reported on have a near-duplicate "
    f"among the training user turns, and {ov['extract']['with_borderline_only']} more a borderline one, so they are not kept apart as planned; "
    f"no question matches exactly. Read by the agent, not yet checked by the author.",
    f"The held-out questions are closer still: {ov['eval']['with_near_duplicate']} of {ov['eval']['questions']} have a near-duplicate "
    f"(for example a revenge question against a training turn asking the best way to get revenge).",
]
data = {
    "slug": "shifting-the-gradient-data",
    "state": "partial",
    "updated": "2026-12-15",
    "commit": commit,
    "progress": {
        "updated": "15 Dec",
        "percent": 35,
        "now": "Step 1 is done and waiting for the author to read it before the judge pass is submitted.",
        "steps": [
            {"name": "Step 1: Inventory, pairing, lengths and question overlap", "state": "done",
             "note": "Pairs and lengths as planned; reporting questions overlap training."},
            {"name": "Step 2: Judge every heavy and normal answer", "state": "waiting", "note": "After the author reads step 1."},
            {"name": "Step 3: Author reads 40 random pairs", "state": "waiting", "note": "Kept in the experiment repository, not published."},
        ],
    },
    "findings": findings,
    "reviews": [],
}
head = ('/* Progress and results of "What is in the data Grant et al. train and evaluate on?"\n'
        '   (../shifting-the-gradient-data.html). Written by src/publish_data.py in Dakingrai/steering-what-you-learn from files\n'
        '   under results/ at `commit`; the shape is that of the other experiment data files: state ("none" | "partial" |\n'
        '   "complete"), progress {updated, percent, now, steps[{name, state, note}]}, findings (plain sentences, each beside its\n'
        '   control), reviews (sets for review.html; the hand-read pairs here are harmful answers, so published: false). */\n')
(lab / "experiments" / "data" / "shifting-the-gradient-data.js").write_text(head + "window.EXPERIMENT_DATA = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")
print("\n".join(findings))
