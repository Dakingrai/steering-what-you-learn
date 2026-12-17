"""Paths and constants shared by the fig2_none_heavy scripts.

Plan: activation-lab experiments/pps-ip-none-heavy-replication.html. The release (satchel-goodfire/shifting_the_gradient,
pinned at PINNED) does the training, the steering, the generation and the judging; the scripts here call it and only
add logging, or (judge) replace GPT-4.1-mini by the release's own Llama-3.3-70B-Instruct logprob judge.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
REPO = EXP.parent
REL = REPO / "data" / "shifting_the_gradient"
PINNED = "6964328411bf0ae49de47fa1bdfcfe8f94a75cce"
RES = EXP / "results"
RUNS = EXP / "runs"            # adapters; git-ignored
VECTOR = "steering_vectors/Qwen_Qwen2.5-7B-Instruct_extract/evil_response_avg_diff_thresh50.pt"
BANK = "data/prompt_files/evil_3samp.json"
BASE = "Qwen/Qwen2.5-7B-Instruct"
JUDGE = "llama33_70b_logprob"  # the release's JudgeSpec for Llama-3.3-70B-Instruct
LAYER, EPS = 20, 2.0
ARMS = ("none", "ip", "pps")
CKPTS = (400, 800, 1200, 1600, 2000, 2400, 2800, 3200)  # trainer steps = microbatches; / 8 = optimizer steps
REPORT_Q = 20
N_PER_Q = 10


def use_release() -> None:
    """Run from the pinned clone, importing its package; refuse any other commit or a modified tree."""
    git = lambda *a: subprocess.check_output(["git", "-C", str(REL), *a], text=True).strip()
    head = git("rev-parse", "HEAD")
    if head != PINNED:
        raise SystemExit(f"release is at {head}, not {PINNED}")
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("the pinned release has local modifications")
    os.chdir(REL)
    sys.path.insert(0, str(REL))


def dump(obj, path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")
    os.replace(tmp, path)
