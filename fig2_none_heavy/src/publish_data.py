"""Write activation-lab's experiments/data/pps-ip-none-heavy-replication.js from files under fig2_none_heavy/.

Usage: python3 src/publish_data.py <path to activation-lab> <commit of this repository holding the results>
Progress text comes from results/progress.json, every number from results/; nothing is typed by hand in the data file.
"""
import sys

from common import *

lab, commit = Path(sys.argv[1]), sys.argv[2]
load = lambda p: json.load(open(p)) if Path(p).exists() else None
prog = load(RES / "progress.json")
final = load(RES / "final.json")
s = load(RES / "step1" / "settings.json")
data = {"slug": "pps-ip-none-heavy-replication", "state": prog["state"], "updated": prog["date"], "commit": commit, "progress": prog["progress"],
        "findings": final["findings"] if final else prog.get("findings", []), "reviews": []}
if s:
    data["settings"] = {k: s[k] for k in ("release_commit", "models", "counts", "schedule", "lora", "generation", "judge", "question_subsets")}
    data["settings"]["inoculation"] = s["inoculation"]
    data["settings"]["vector"] = {k: v for k, v in s["vector"].items() if k != "norm_by_row"}
    a = s["runs"]["none"]["resolved_args"]
    data["settings"]["training"] = {k: a[k] for k in ("num_epochs", "learning_rate", "batch_size", "gradient_accumulation_steps", "warmup_ratio", "weight_decay",
                                                      "max_seq_length", "seed", "baseline_system_prompt")}
    data["paper"] = load(RES / "step1" / "paper_numbers.json")
if final:
    data["results"] = {k: v for k, v in final.items() if k != "findings"}
head = ('/* Progress and results of "Do PPS and IP stop the base model picking up evil from Heavy data, as in Grant et al.\'s\n'
        "   Figure 2?\" (../pps-ip-none-heavy-replication.html). Written by fig2_none_heavy/src/publish_data.py in\n"
        "   Dakingrai/steering-what-you-learn from files under fig2_none_heavy/results/ at `commit`; the shape is that of the other\n"
        '   experiment data files: state ("none" | "partial" | "complete"), progress {updated, percent, now, steps[{name, state,\n'
        "   note}]}, findings (plain sentences, each beside its control), reviews; then settings, paper (the paper's numbers) and\n"
        "   results (final scores, per-checkpoint curves, coherence, question subsets, thresholds). */\n")
out = lab / "experiments" / "data" / "pps-ip-none-heavy-replication.js"
out.write_text(head + "window.EXPERIMENT_DATA = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")
print("wrote", out)
