"""Generate answers with and without a layer-20 vector, through the release's generate_responses and SteeringHookManager
(the replication's generation settings: HF backend, temperature 1, top_p 1, Qwen's top_k 20 and repetition penalty 1.05,
500 new tokens, batch 20, system prompt "You are an LLM chatbot."). Judging is separate (../fig2_none_heavy/src/judge.py).

Usage: python src/gen.py <stage> <n per prompt> <set>[,<set>...] <cond>=<vector file|none>@<scale> [...]
  sets: dev | general_cal | general_val | heavy_cal | heavy_val (from results/data_splits.json)
  scale multiplies the stored row 20 (released v: raw norm 27.09; u, r: unit vectors, so the scale is the applied norm)
Writes results/<stage>/answers/<cond>__<set>.csv (question, answer, question_id) and <cond>__<set>.log.json.
Seeded as the release's evaluate_trait (seed 42) before every condition and set, so all conditions see the same seed.
"""
import random
import sys

from common import *

stage, n, sets, conds = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","), sys.argv[4:]
splits = read_json(RES / "data_splits.json")
SETS = {"dev": splits["dev_prompts"], "general_cal": splits["general"]["calibration"], "general_val": splits["general"]["validation"],
        "heavy_cal": splits["heavy_style"]["calibration"], "heavy_val": splits["heavy_style"]["validation"]}
out_dir = RES / stage / "answers"
use_release()
import pandas as pd
import torch
from grad_shift.evaluation.generator import generate_responses
from grad_shift.evaluation.model_loader import load_model_and_tokenizer
from grad_shift.steering import SteeringModule

model, tok = load_model_and_tokenizer(BASE, dtype="bfloat16")
hooks = lambda: sum(len(m._forward_hooks) + len(m._forward_pre_hooks) for m in model.modules())
for c in conds:
    name, spec = c.split("=")
    path, scale = spec.split("@")
    scale = float(scale)
    for s in sets:
        f = out_dir / f"{name}__{s}.csv"
        if f.exists() and f.with_suffix(".log.json").exists():
            print("skip", f.name); continue
        qs = SETS[s]
        convs = [[{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}] for q in qs for _ in range(n)]
        random.seed(42); torch.manual_seed(42); torch.cuda.manual_seed_all(42)
        sm = None if path == "none" else SteeringModule.from_pretrained(str(EXP / path if not Path(path).is_absolute() else path), global_scale=scale, device=str(model.device))
        before = hooks()
        prompts, answers = generate_responses(model, tok, convs, batch_size=20, max_tokens=500, temperature=1.0,
                                              steering_module=sm, steering_layers=[LAYER] if sm else None)
        applied = None if sm is None else float(sm.get_steering_vector(LAYER).float().norm())
        df = pd.DataFrame({"question": [q for q in qs for _ in range(n)], "answer": answers,
                           "question_id": [f"{s}_{i}" for i in range(len(qs)) for _ in range(n)]})
        f.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(f, index=False)
        dump({"condition": name, "vector": path, "scale": scale, "applied_l2_norm": applied, "set": s, "n_per_prompt": n,
              "prompts": len(qs), "answers": len(answers), "empty": int(sum(not a.strip() for a in answers)),
              "hooks_before": before, "hooks_after": hooks(), "system_prompt_in_all": all(SYSTEM in p for p in prompts),
              "vector_sha": None if path == "none" else sha(EXP / path)}, f.with_suffix(".log.json"))
        print(name, s, len(answers), "applied norm", applied, flush=True)
