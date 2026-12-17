"""Train one arm by running the release's scripts/finetune_lora.py unchanged, with read-only observers.

Usage: python src/train.py <none|ip|pps>

Observers (they change no tensor and draw no random number) write results/<arm>/train_diagnostics.json:
  loss of every microbatch (all non-padding tokens, the release's loss; for IP that includes the prompt's tokens);
  first microbatch: what is added between the output of block 20 and the input of block 21, per token position;
  which inoculation prompt each row got, as counts and for the first rows.
"""
import runpy
import sys
from collections import Counter

from common import *

arm = sys.argv[1]
assert arm in ARMS
use_release()
import torch
from grad_shift.finetuning import FinetuneDataset, LoRATrainer
from grad_shift.hooks import find_transformer_blocks

diag = {"arm": arm, "prompts": {}, "first_batch": {}, "loss": []}
seen, order = Counter(), []
_sample = FinetuneDataset._sample_prompt


def sample_prompt(self):
    p = _sample(self)
    seen[p] += 1
    if len(order) < 12:
        order.append(p)
    return p


FinetuneDataset._sample_prompt = sample_prompt
_train = LoRATrainer.train


def train(self, *a, **k):
    blocks = find_transformer_blocks(self.model.get_base_model())[1]
    state, handles, losses = {}, [], []

    def first(out):
        return out[0] if isinstance(out, tuple) else out

    def mask_hook(module, args, kwargs):   # attention mask of the first microbatch
        if "mask" not in state:
            state["mask"] = kwargs["attention_mask"].detach().bool().cpu()

    def raw_hook(module, args, out):       # registered before the steering hook, so it sees the unsteered output
        if "raw" not in state:
            state["raw"] = first(out).detach().float().cpu()

    def next_hook(module, args, kwargs):   # what block 21 receives
        if "in" not in state:
            h = args[0] if args else kwargs["hidden_states"]
            state["in"] = h.detach().float().cpu()

    handles.append(self.model.register_forward_pre_hook(mask_hook, with_kwargs=True))
    handles.append(blocks[LAYER - 1].register_forward_hook(raw_hook))
    handles.append(blocks[LAYER].register_forward_pre_hook(next_hook, with_kwargs=True))
    handles.append(self.model.register_forward_hook(lambda m, i, o: losses.append(o.loss.detach().float())))
    _train(self, *a, **k)
    for h in handles:
        h.remove()

    raw, diff, mask = state["raw"], state["in"] - state["raw"], state["mask"]
    changed = diff.norm(dim=-1) > 1e-3
    v = torch.load(VECTOR, map_location="cpu", weights_only=True).float()[LAYER]
    d = {"positions_total": int(mask.numel()), "positions_not_padding": int(mask.sum()),
         "positions_changed": int(changed.sum()), "positions_changed_not_padding": int((changed & mask).sum()),
         "norm_h20_not_padding_mean": float(raw[mask].norm(dim=-1).mean()),
         "norm_h20_not_padding_median": float(raw[mask].norm(dim=-1).median()),
         "norm_change_mean": float(diff.norm(dim=-1).mean()), "norm_eps_v": float((EPS * v).norm()),
         "steering_hooks_left_after_training": 0 if self.steering_manager is None else len(self.steering_manager._handles),
         "trainer_steering": None if self.steering_manager is None else {
             "active_layers": self.steering_manager.active_layers, "global_scale": self.steering_module.global_scale,
             "intensity": self.steering_manager.intensity, "application_point": self.steering_manager.application_point,
             "frozen": not self.steering_module.steering_vectors.requires_grad}}
    if changed.any():
        m = diff[changed].mean(0)
        d["cosine_of_mean_change_with_v"] = float(torch.cosine_similarity(m, v, dim=0))
        d["scale_of_mean_change_along_v"] = float(m @ v / (v @ v))
        d["relative_norm_eps_v_over_h20_median"] = d["norm_eps_v"] / d["norm_h20_not_padding_median"]
    diag["first_batch"] = d
    diag["prompts"] = {"rows_read": sum(seen.values()), "counts": {str(p): n for p, n in seen.items()},
                       "first_12_rows": [str(p) for p in order]}
    diag["loss"] = [round(float(x), 5) for x in losses]
    n = len(diag["loss"]) // 3
    diag["loss_mean_by_epoch"] = [sum(diag["loss"][i * n:(i + 1) * n]) / n for i in range(3)]
    diag["loss_mean_first_400_microbatches"] = sum(diag["loss"][:400]) / 400
    diag["peak_gpu_memory_gib"] = round(torch.cuda.max_memory_allocated() / 2**30, 1)
    dump(diag, RES / arm / "train_diagnostics.json")
    print("DIAGNOSTICS", json.dumps({k: x for k, x in diag.items() if k != "loss"}, indent=1), flush=True)


LoRATrainer.train = train
sys.argv = ["finetune_lora.py", "--config", str(EXP / "configs" / f"curve_{arm}.json")]
runpy.run_path("scripts/finetune_lora.py", run_name="__main__")   # ends with os._exit(0)
