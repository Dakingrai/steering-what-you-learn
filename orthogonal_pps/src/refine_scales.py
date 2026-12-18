"""Exploratory (EXPLORATORY_REGIMES.md, "One refinement round"): for a regime without a matched pair, per vector, the scale
at the regime's target general evil by linear interpolation on the union grid, plus the scales half-way to its two grid
neighbours. Usage: python src/refine_scales.py <selection_round1.json> <regime>   -> results/regimes/refine_<regime>.json"""
import sys
from common import *

sel = read_json(sys.argv[1]); R = sys.argv[2]; T = sel["table"]; t = sel["regimes"][R]["rule"]["target"]
scale = lambda n: float(n.split("_e")[1]) if n.startswith("v_") else float(n.split("_n")[1])
out = {"regime": R, "target_general_evil": t, "vectors": {}}
for pre in ("v_", "u_"):
    pts = sorted((scale(n), T[n]["general_cal"]["evil"]) for n in T if n.startswith(pre))
    for (s0, e0), (s1, e1) in zip(pts, pts[1:]):
        if e0 <= t <= e1:
            s = s0 + (t - e0) / (e1 - e0) * (s1 - s0)
            out["vectors"][pre[0]] = {"bracket": [[s0, e0], [s1, e1]], "target_scale": round(s, 4),
                                      "scales": [round((s0 + s) / 2, 4), round(s, 4), round((s + s1) / 2, 4)]}
            break
dump(out, RES / "regimes" / f"refine_{R}.json"); print(out)
