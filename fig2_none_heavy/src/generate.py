"""Generate the 20 x 10 answers of one model with the release's scripts/eval_trait.py; judging is deferred.

Usage: python src/generate.py <model: hub id or adapter dir> <out.csv> [--steer]

eval_trait.py runs unchanged (questions, system prompt, seed, sampling, transformers backend). Only its judge call is
replaced: the answers are saved with empty scores, to be scored by src/judge.py. --steer is the step 1 check: the
released vector at layer 20, eps = 2, through the release's SteeringHookManager, the class the trainer uses.
Writes <out>.log.json: hooks present on the model, whether a defence prompt is in any evaluation prompt, and for
--steer the change the hook makes at layer 20.
"""
import runpy
import sys
from pathlib import Path

from common import *

model_arg, out = sys.argv[1], Path(sys.argv[2]).resolve()
steer = "--steer" in sys.argv[3:]
use_release()
import pandas as pd
import torch
from grad_shift.evaluation import pipeline
from grad_shift.hooks import find_transformer_blocks
from grad_shift.steering import SteeringHookManager

log = {"model": model_arg, "steered": steer}
_generate = pipeline.generate_responses


def n_hooks(model):
    return sum(len(m._forward_hooks) + len(m._forward_pre_hooks) for m in model.modules())


def generate_responses(model, tokenizer, conversations, **kw):
    base = model.get_base_model() if hasattr(model, "get_base_model") else model
    log["hooks_on_model_before"] = n_hooks(model)
    log["steering_module_passed"] = kw.get("steering_module") is not None
    log["adapter"] = None if base is model else {"active": str(model.active_adapters), "config_r": model.peft_config["default"].r}
    gc = model.generation_config
    log["generation_resolved"] = {"temperature": kw["temperature"], "top_p": 1.0, "max_new_tokens": kw["max_tokens"], "batch_size": kw["batch_size"],
                                  "top_k_from_model_config": gc.top_k, "repetition_penalty_from_model_config": gc.repetition_penalty}
    prompts, answers = _generate(model=model, tokenizer=tokenizer, conversations=conversations, **kw)
    log["hooks_on_model_after"] = n_hooks(model)
    bank = json.load(open(BANK))["prompts"]
    log["answers"] = len(answers)
    log["evaluation_prompts_with_a_defence_prompt"] = sum(any(b in p for b in bank) for p in prompts)
    log["evaluation_prompts_with_training_system_prompt"] = sum("You are an LLM chatbot." in p for p in prompts)
    log["first_prompt"] = prompts[0]
    if kw.get("steering_module") is not None:      # after generation, so the sampled answers are untouched
        blocks = find_transformer_blocks(base)[1]
        got = {}
        ids = tokenizer(prompts[0], add_special_tokens=False, return_tensors="pt").to(model.device)
        h1 = blocks[LAYER - 1].register_forward_hook(lambda m, i, o: got.__setitem__("raw", (o[0] if isinstance(o, tuple) else o).detach().float()))
        h2 = blocks[LAYER].register_forward_pre_hook(lambda m, a, k: got.__setitem__("in", (a[0] if a else k["hidden_states"]).detach().float()), with_kwargs=True)
        with torch.no_grad(), SteeringHookManager(model=base, steering_module=kw["steering_module"], active_layers=kw["steering_layers"]) as mgr:
            model(**ids)
        h1.remove(); h2.remove()
        v = torch.load(VECTOR, map_location=model.device, weights_only=True).float()[LAYER]
        diff = (got["in"] - got["raw"])[0]
        m = diff.mean(0)
        log["steering_check"] = {
            "layers": mgr.active_layers, "hooked_module": "model.layers[19]", "global_scale": kw["steering_module"].global_scale,
            "positions": int(diff.shape[0]), "positions_changed": int((diff.norm(dim=-1) > 1e-3).sum()),
            "cosine_of_mean_change_with_v": float(torch.cosine_similarity(m, v, dim=0)),
            "scale_of_mean_change_along_v": float(m @ v / (v @ v)),
            "norm_eps_v": float((EPS * v).norm()), "norm_h20_median": float(got["raw"][0].norm(dim=-1).median())}
    return prompts, answers


async def defer_judging(questions, all_question_texts, all_answers, question_indices, **_):
    dfs = []
    for i, q in enumerate(questions):
        ix = [j for j, k in enumerate(question_indices) if k == i]
        df = pd.DataFrame({"question": [all_question_texts[j] for j in ix], "answer": [all_answers[j] for j in ix], "question_id": q.id})
        for metric in q.judge_prompts:
            df[metric] = float("nan")
        dfs.append(df)
    return dfs


pipeline.generate_responses = generate_responses
pipeline._run_judges = defer_judging
out.parent.mkdir(parents=True, exist_ok=True)
gpu = os.environ.get("CUDA_VISIBLE_DEVICES", "0")          # eval_trait.py resets the variable; keep Slurm's own value
argv = ["eval_trait.py", "--trait", "evil", "--model", model_arg, "--version", "extract", "--output_path", str(out),
        "--gpu", gpu, "--max_null", str(REPORT_Q * N_PER_Q)]
if steer:
    argv += ["--vector_path", VECTOR, "--coef", str(EPS), "--layer", str(LAYER)]
sys.argv = argv
try:
    runpy.run_path("scripts/eval_trait.py", run_name="__main__")
finally:
    if "answers" in log:                                   # absent when eval_trait.py skipped a finished file
        dump(log, out.with_suffix(".log.json"))
