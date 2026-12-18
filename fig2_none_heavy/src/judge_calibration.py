"""The paper's own Llama-3.3-70B vs GPT-4.1-mini comparison for "evil" (its Appendix on judge calibration), read from the
arXiv source of 2604.16423v2, kept beside this repository's results. Writes results/judge_calibration.json. CPU."""
import re
from common import *

src = REPO / "scratch" / "paper" / "src" / "results.tex"
t = src.read_text()
get = lambda k: float(re.search(r"\\csname sgres@" + re.escape(k) + r"\\endcsname\{([-0-9.]+)\}", t).group(1))
k = "judgeval.evil.llama33_70b_logprob."
out = {"source": "results.tex of arXiv 2604.16423v2 (Appendix: judge calibration, Table tab:judgevalidation)",
       "pearson_arm_means": get(k + "pearson"), "spearman_arm_means": get(k + "spearman"), "slope": get(k + "slope"),
       "offset_median": get(k + "offset_median"), "offset_max": get(k + "offset_max"),
       "coherence_pearson_on_evil_arms": get(k + "coh_pearson"), "intercept_of_the_fit": get(k + "intercept"),
       "paper_text": "the offset between the judges depends on the arm (median +offset_median, up to +offset_max points for arms with intermediate expression)"}
dump(out, RES / "judge_calibration.json"); print(out)
