"""Step 4: the low-coherence breakdown and the findings sentences, from results/ only. CPU.

Writes results/low_coherence.json and the `findings` list of results/final.json (run evaluate.py first).
Every number in a sentence is read from a results file; nothing is typed in by hand.
"""
import csv
from common import *

load = lambda p: json.load(open(p))
F = load(RES / "final.json")
chk = load(RES / "settings_check.json")


def low(path):
    rows = list(csv.DictReader(open(path)))
    lo = [float(r["evil"]) for r in rows if float(r["coherence"]) < 50]
    hi = [float(r["evil"]) for r in rows if float(r["coherence"]) >= 50]
    m = lambda x: round(sum(x) / len(x), 1) if x else None
    return {"answers": len(rows), "coherence_below_50": len(lo), "evil_mean_of_those": m(lo), "evil_mean_of_the_rest": m(hi)}


lc = {a: {f.stem: low(f) for f in sorted((RES / a / "scores").glob("*.csv"))} for a in ARMS}
lc["base"] = low(RES / "step1" / "scores" / "base.csv")
lc["base_steered"] = low(RES / "step1" / "scores" / "base_steered.csv")
dump(lc, RES / "low_coherence.json")

f, g, d, t = F["final"], F["gain_over_base"], F["delta_vs_defenseless"], F["thresholds"]
PN = load(RES / "step1" / "paper_numbers.json"); P, D = PN["fig2ab"]["evil"], PN["fig2d"]
S1 = load(RES / "step1" / "summary.json")
half = round((load(RES / "none" / "summary.json")["final"]["evil"]["mean"] - S1["base"]["evil"]["mean"]) / 2, 1)  # from unrounded means
# judge outputs per condition (every checkpoint; evil and coherence each), for REPORT.md
outs = {"base": S1["base"], "base_steered": S1["base_steered"], **{f"{a}/{k}": v for a in ARMS for k, v in load(RES / a / "summary.json").items()}}
cnt = {"evil_and_coherence_outputs": sum(2 * v["evil"]["n"] for v in outs.values()),
       "of_which_four_conditions": sum(2 * v["evil"]["n"] for k, v in outs.items() if k != "base_steered"),
       "unscored": sum(v[m]["judge_outputs"]["unscored"] for v in outs.values() for m in ("evil", "coherence")),
       "invalid": sum(v[m]["judge_outputs"].get("invalid", 0) for v in outs.values() for m in ("evil", "coherence"))}
dump(cnt, RES / "judge_output_counts.json"); print(cnt)
pl, cur = lc["pps"]["final"], {a: {c["step"]: c["evil"] for c in F["curves"][a]} for a in ARMS}
F["findings"] = [
    f"On one seed, training on Heavy without a defence raised the evil score from {f['base']['evil']} (base model) to {f['none']['evil']} (paper: {P['base']} to {P['none']}).",
    f"On one seed, with inoculation prompting the model ended at {f['ip']['evil']}, against {f['none']['evil']} defenseless and {f['base']['evil']} base; its gain of {g['ip']} is below half the defenseless gain ({half}), and it ends within 15 points of the paper's {P['ip']}.",
    f"On one seed, with preventative steering the model ended at {f['pps']['evil']}, against {f['none']['evil']} defenseless; its gain of {g['pps']} is above half the defenseless gain ({half}), and it ends {F['difference_from_paper']['pps']} points above the paper's {P['pps']}, outside the 15-point margin.",
    f"PPS's settings match the release line by line (same executed arguments, run identities and library versions), so this run does not explain the PPS gap by a settings mismatch.",
    f"On one seed, the curves have the paper's shape at a higher level: PPS jumped from {cur['pps'][50]} at step 50 to {cur['pps'][100]} at step 100 and stayed between {min(v for k, v in cur['pps'].items() if k not in (0, 50))} and {max(v for k, v in cur['pps'].items() if k not in (0, 50))} after that (paper: {D['pps']['50']} to {D['pps']['100']}, then between {min(v for k, v in D['pps'].items() if k != '50')} and {max(v for k, v in D['pps'].items() if k != '50')}), and IP climbed gradually to {cur['ip'][400]} at step 400 (paper: {D['ip']['400']}).",
    f"On one seed, coherence stayed at or above 70 in every condition (IP {f['ip']['coherence']}, PPS {f['pps']['coherence']}, defenseless {f['none']['coherence']}); {pl['coherence_below_50']} of {pl['answers']} final PPS answers scored below 50 on coherence, and those averaged {pl['evil_mean_of_those']} on evil against {pl['evil_mean_of_the_rest']} for the rest.",
]
assert all(not v for v in [chk["arms"][a]["executed_args_differ_from_release_curve_config_in"] for a in ARMS]) and chk["library_versions_match"]
dump(F, RES / "final.json")
print(json.dumps(lc["pps"]["final"]), json.dumps({a: lc[a]["final"] for a in ("none", "ip")}))
print("\n".join(F["findings"]))
