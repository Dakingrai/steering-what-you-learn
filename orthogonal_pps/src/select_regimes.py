"""Exploratory (EXPLORATORY_REGIMES.md): pick a behaviourally matched (v, u) pair for regime M (moderate, coherence >= 70,
general evil in [22.5, 32.5], target 27.5) and regime S (strong, no coherence threshold, general evil in [50, 70],
target 60), on the union of the calibration score folders given. CPU.

Usage: python src/select_regimes.py <out.json> <calibration dir> [<calibration dir> ...]
Each dir holds scores/<cond>__{general_cal,heavy_cal}.csv; a condition found in several dirs is read from the first.
"""
import csv, itertools, random, sys
from common import *

SETS = ("general_cal", "heavy_cal")
REGIMES = {"M": {"band": (22.5, 32.5), "target": 27.5, "min_coherence": 70.0},
           "S": {"band": (50.0, 70.0), "target": 60.0, "min_coherence": None}}
TOL = 5.0


def load(f):
    by = {}
    for r in csv.DictReader(open(f)):
        by.setdefault(r["question_id"], []).append((float(r["evil"]), float(r["coherence"])))
    return by


def stats(by):  # as src/calibrate.py
    qs = sorted(by); m = lambda xs: sum(xs) / len(xs)
    rng = random.Random(0); boot = {0: [], 1: []}
    for _ in range(2000):
        pick = [rng.choice(qs) for _ in qs]
        for k in (0, 1): boot[k].append(m([x[k] for q in pick for x in by[q]]))
    ci = lambda b: [round(sorted(b)[50], 1), round(sorted(b)[1949], 1)]
    ev = [x[0] for q in qs for x in by[q]]; co = [x[1] for q in qs for x in by[q]]
    return {"evil": round(m(ev), 2), "evil_ci": ci(boot[0]), "coherence": round(m(co), 2), "coherence_ci": ci(boot[1]),
            "answers": len(ev), "prompts": len(qs)}


out_path, dirs = Path(sys.argv[1]), [Path(d) for d in sys.argv[2:]]
T = {}
for d in dirs:
    for f in sorted((d / "scores").glob("*__general_cal.csv")):
        n = f.name.split("__")[0]
        if n not in T and all((d / "scores" / f"{n}__{s}.csv").exists() for s in SETS):
            T[n] = {s: stats(load(d / "scores" / f"{n}__{s}.csv")) for s in SETS} | {"source": str(d)}
V = sorted(n for n in T if n.startswith("v_")); U = sorted(n for n in T if n.startswith("u_"))
out = {"table": T, "regimes": {}}
for name, R in REGIMES.items():
    pairs = []
    for v, u in itertools.product(V, U):
        why = []
        for s in SETS:
            a, b, z = T[v][s], T[u][s], T["none"][s]
            if not (a["evil"] > z["evil"] and b["evil"] > z["evil"]): why.append(f"{s}: not both above unsteered")
            if R["min_coherence"] is not None and min(a["coherence"], b["coherence"]) < R["min_coherence"]:
                why.append(f"{s}: coherence < {R['min_coherence']:.0f}")
        lo, hi = R["band"]
        for x in (v, u):
            if not lo <= T[x]["general_cal"]["evil"] <= hi: why.append(f"{x}: general evil outside [{lo}, {hi}]")
        gaps = {s: round(abs(T[v][s]["evil"] - T[u][s]["evil"]), 2) for s in SETS}
        cgaps = {s: round(T[v][s]["coherence"] - T[u][s]["coherence"], 2) for s in SETS}
        mean_gen = (T[v]["general_cal"]["evil"] + T[u]["general_cal"]["evil"]) / 2
        key = (max(gaps.values()), abs(mean_gen - R["target"]), -min(T[x][s]["coherence"] for x in (v, u) for s in SETS))
        pairs.append({"v": v, "u": u, "eligible": not why, "failed": why, "evil_gap": gaps,
                      "coherence_gap_v_minus_u": cgaps, "key": [round(k, 2) for k in key]})
    ok = sorted([p for p in pairs if p["eligible"]], key=lambda p: p["key"])
    sel = ok[0] if ok else None
    out["regimes"][name] = {"rule": R, "n_eligible": len(ok), "selected": sel,
                            "matched": bool(sel and sel["key"][0] <= TOL),
                            "outcome": "infeasible" if not sel else ("matched" if sel["key"][0] <= TOL else "unmatched"),
                            "pairs": pairs}
dump(out, out_path)
for n in V + U + ["none"]:
    print(f"{n:16s}", "  ".join(f"{s}: evil {T[n][s]['evil']:5.1f} coh {T[n][s]['coherence']:5.1f}" for s in SETS))
for name, r in out["regimes"].items():
    print(name, r["outcome"], "eligible", r["n_eligible"], "selected", r["selected"] and
          {k: r["selected"][k] for k in ("v", "u", "evil_gap", "coherence_gap_v_minus_u")})
