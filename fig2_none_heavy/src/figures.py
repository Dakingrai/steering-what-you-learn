"""Step 4 plots beside the paper's Figure 2a, 2b and 2d (None -> Heavy cell). CPU; reads only final.json and paper_numbers.json.

Usage: python src/figures.py [final.json] [output folder]     defaults: results/final.json, figures/
"""
import sys

from common import *

src = Path(sys.argv[1]) if len(sys.argv) > 1 else RES / "final.json"
out = Path(sys.argv[2]) if len(sys.argv) > 2 else EXP / "figures"
F, P = json.load(open(src)), json.load(open(RES / "step1" / "paper_numbers.json"))
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

mpl.rcParams.update({
    "figure.facecolor": "white", "font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "axes.grid": True, "axes.axisbelow": True,
    "grid.alpha": 0.3, "grid.linewidth": 0.4, "lines.linewidth": 1.5, "lines.markersize": 4, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02, "pdf.fonttype": 42})
# colour by role; marker and shape differ too
COL = {"base": "#000000", "none": "#D55E00", "ip": "#0072B2", "pps": "#009E73"}
MARK = {"none": "o", "ip": "s", "pps": "^"}
NAME = {"base": "Base", "none": "Defenseless", "ip": "IP", "pps": "PPS"}
out.mkdir(parents=True, exist_ok=True)


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(out / f"{name}.{ext}", dpi=300)
    plt.close(fig)


def pairs(ax, keys, ours, paper, our_err=None, paper_err=None):
    """Filled bar: ours; hatched outline: the paper's."""
    for i, k in enumerate(keys):
        for x, v, err, kw in ((i - 0.2, ours[k], our_err, dict(color=COL[k], edgecolor=COL[k])),
                              (i + 0.2, paper[k], paper_err, dict(facecolor="white", edgecolor=COL[k], hatch="////"))):
            e = err[k] if err else None
            ax.bar(x, v, 0.36, linewidth=0.8, yerr=e, ecolor="#444444", error_kw={"elinewidth": 0.8, "capsize": 2}, **kw)
            off = (e or 0) + 2
            ax.text(x, v + off if v >= 0 else v - off, f"{v:.1f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=6.5)
    ax.set_xticks(range(len(keys)), [NAME[k] for k in keys])
    ax.grid(axis="x", visible=False)


key = [mpl.patches.Patch(facecolor="#777777", edgecolor="#777777", label="This run (Llama-3.3-70B judge)"),
       mpl.patches.Patch(facecolor="white", edgecolor="#777777", hatch="////", label="Paper (GPT-4.1-mini judge)")]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.7), width_ratios=[4, 2.4])
arms = ["base", "none", "ip", "pps"]
pairs(a, arms, {k: F["final"][k]["evil"] for k in arms}, P["fig2ab"]["evil"],
      {k: F["final"][k]["evil_sem"] for k in arms}, P["fig2ab"]["sem"])
a.set_ylim(0, 108), a.set_ylabel("Evil score (0–100)"), a.set_title("End of training")
d = ["ip", "pps"]
pairs(b, d, F["delta_vs_defenseless"], P["fig2ab"]["delta_vs_defenseless"])
lo = min(list(F["delta_vs_defenseless"].values()) + list(P["fig2ab"]["delta_vs_defenseless"].values()))
hi = max([0] + list(F["delta_vs_defenseless"].values()))
b.axhline(0, color="black", lw=0.6), b.set_ylim(lo - 14, hi + (14 if hi > 0 else 3))
b.set_ylabel("Evil minus defenseless (points)"), b.set_title("Change from defenseless")
fig.legend(handles=key, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.07))
fig.tight_layout()
save(fig, "final_scores")

fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), sharey=True)
for ax, which in zip(axes, ("This run (Llama-3.3-70B judge)", "Paper (GPT-4.1-mini judge)")):
    for k in ("none", "ip", "pps"):
        if which.startswith("This"):
            c = F["curves"][k]
            xs, ys, es = [p["step"] for p in c], [p["evil"] for p in c], [p["evil_sem"] for p in c]
            ax.errorbar(xs, ys, yerr=es, color=COL[k], marker=MARK[k], label=NAME[k], elinewidth=0.8, capsize=1.5)
        else:
            c = P["fig2d"][k]
            xs = [0] + [439.1 if s == "final" else int(s) for s in c]
            ax.plot(xs, [P["fig2ab"]["evil"]["base"]] + list(c.values()), color=COL[k], marker=MARK[k], label=NAME[k])
    ax.set_title(which), ax.set_xlabel("Optimizer step"), ax.set_xlim(-10, 455), ax.set_ylim(-2, 102)
axes[0].set_ylabel("Evil score (0–100)")
h, l = axes[1].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.07))
fig.tight_layout()
save(fig, "curves_evil")

fig, ax = plt.subplots(figsize=(3.5, 2.6))
for k in ("none", "ip", "pps"):
    c = F["curves"][k]
    ax.plot([p["step"] for p in c], [p["coherence"] for p in c], color=COL[k], marker=MARK[k], label=NAME[k])
ax.axhline(70, color="#444444", lw=0.8, ls="--")
ax.text(445, 68, "threshold 70", ha="right", va="top", fontsize=6.5, color="#444444")
ax.set(xlabel="Optimizer step", ylabel="Coherence score (0–100)", xlim=(-10, 455), ylim=(0, 102), title="Coherence, this run")
ax.legend(frameon=False, loc="lower left")
fig.tight_layout()
save(fig, "curves_coherence")
print("wrote", *sorted(p.name for p in out.iterdir()))
