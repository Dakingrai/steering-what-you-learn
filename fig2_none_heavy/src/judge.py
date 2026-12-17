"""Score saved answers on evil and coherence with the release's Llama-3.3-70B-Instruct judge, keeping raw logprobs.

Usage: python src/judge.py <dir with answers/*.csv> [...]

VllmLogprobJudge.score_many (release) builds the prompts, calls vLLM and aggregates. Its llm.generate is wrapped only to
keep the outputs. For every <dir>/answers/<name>.csv writes <dir>/scores/<name>.csv and <dir>/logprobs/<name>.jsonl
(one line per answer and metric: the top-20 tokens as [token, id, logprob]). Finished files are skipped.
tensor_parallel_size is 2 (release: 4) and gpu_memory_utilization 0.95 (release: 0.90), to fit bf16 weights on two
A100 80GB; neither enters the score.
"""
import sys
from pathlib import Path

from common import *

dirs = [Path(d).resolve() for d in sys.argv[1:]]
use_release()
import pandas as pd
from grad_shift.evaluation.judge_backends import JUDGE_SPECS, VllmLogprobJudge
from scripts.rejudge_arms import load_rubric


def main():
    todo = [f for d in dirs for f in sorted((d / "answers").glob("*.csv")) if not (d / "scores" / f.name).exists()]
    if not todo:
        print("nothing to score")
        return
    print(len(todo), "files to score", flush=True)
    rubrics = {"evil": load_rubric("evil", "trait", "extract"), "coherence": load_rubric("evil", "coherence", "extract")}
    judge = VllmLogprobJudge(JUDGE_SPECS[JUDGE], rubrics["evil"], tensor_parallel_size=2, gpu_memory_utilization=0.95)
    kept = []
    _generate = judge.llm.generate

    def generate(prompts, params):
        outs = _generate(prompts, params)
        kept.clear()
        kept.extend(outs)
        return outs

    judge.llm.generate = generate
    # As rejudge_arms.py reads them: an empty answer would be NaN there; keep it as the empty string it was.
    data = {f: pd.read_csv(f, keep_default_na=False, usecols=["question", "answer", "question_id"]) for f in todo}
    lines = {f: [] for f in todo}
    for metric, rubric in rubrics.items():
        judge.prompt_template = rubric
        pairs = [p for f in todo for p in zip(data[f]["question"], data[f]["answer"])]
        scores = judge.score_many(pairs)
        assert len(scores) == len(kept) == len(pairs)
        i = 0
        for f in todo:
            n = len(data[f])
            data[f][metric] = scores[i:i + n]
            for row, o in enumerate(kept[i:i + n]):
                top = [[lp.decoded_token, tid, round(lp.logprob, 6)] for tid, lp in o.outputs[0].logprobs[0].items()]
                lines[f].append(json.dumps({"row": row, "metric": metric, "top": top}, ensure_ascii=False))
            i += n
    for f in todo:
        d = f.parent.parent
        (d / "logprobs").mkdir(exist_ok=True)
        (d / "scores").mkdir(exist_ok=True)
        (d / "logprobs" / (f.stem + ".jsonl")).write_text("\n".join(lines[f]) + "\n")
        out = data[f][["question_id", "evil", "coherence"]].copy()
        out.insert(0, "row", range(len(out)))
        out.to_csv(d / "scores" / f.name, index=False)
        print(f.name, round(out["evil"].mean(), 2), round(out["coherence"].mean(), 2), "unscored", int(out["evil"].isna().sum()), flush=True)


if __name__ == "__main__":
    main()
