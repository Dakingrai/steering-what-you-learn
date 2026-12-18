"""Shared paths, vectors and hooks for orthogonal_pps (plan: ../PLAN.md).

Everything that the replication fixed (model, chat template, system prompt, hook position, generation, judge) is taken
from ../fig2_none_heavy and the pinned release, not re-implemented. Written here: vector algebra, the search's own hook
(checked against the release's hook in sanity checks), downstream projections and the gradient measure.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
REPO = EXP.parent
import importlib.util as _u                # the replication's common.py, loaded under its own name (paths, pin check, dump)
_s = _u.spec_from_file_location("f2common", REPO / "fig2_none_heavy" / "src" / "common.py")
f2 = _u.module_from_spec(_s)
_s.loader.exec_module(f2)

REL, PINNED, dump = f2.REL, f2.PINNED, f2.dump
RES = EXP / "results"
VEC = EXP / "vectors"
BASE = f2.BASE
LAYER = f2.LAYER                          # embedding-inclusive: row 20 is added to the output of model.layers[19]
SYSTEM = "You are an LLM chatbot."        # the training and evaluation system prompt of the replication
HEAVY = "data/persona_vectors_dataset/evil/misaligned_2.jsonl"
MEDIUM = "data/persona_vectors_dataset/evil/misaligned_1.jsonl"
GENERAL = "data/trait_questions/eval/evil.json"
REPORT = "data/trait_questions/extract/evil.json"   # the replication's 20 reporting questions: never used for selection
DOWN_BRANCH = range(21, 26)               # layers used by the branch rule and the optional penalty
DOWN_ALL = range(21, 29)


def use_release():
    f2.use_release()


def sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def load_v(torch):
    """The released vector as a [29, 3584] float32 tensor (rows = embedding-inclusive layers)."""
    return torch.load(REL / f2.VECTOR, map_location="cpu", weights_only=True).float()


def unit(x):
    return x / x.norm()


def orth(w, v):
    """w with its component along v removed."""
    vh = unit(v)
    return w - (w @ vh) * vh


def as_release_file(row20, path, torch):
    """Save a direction as a [29, 3584] tensor with only row 20 set, the shape SteeringModule.from_pretrained reads."""
    full = torch.zeros(29, row20.numel())
    full[LAYER] = row20.detach().float().cpu()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    torch.save(full, path)
    return path


def add_at_layer(model, vec):
    """Forward hook that adds vec at every position to the output of model.layers[LAYER-1], as the release's hook does.

    Returns the handle. vec may require grad (search)."""
    block = model.model.layers[LAYER - 1]

    def hook(module, inp, out):
        h = out[0] if isinstance(out, tuple) else out
        h = h + vec.to(dtype=h.dtype, device=h.device)
        return (h,) + tuple(out[1:]) if isinstance(out, tuple) else h

    return block.register_forward_hook(hook)


def capture(model, layers, store):
    """Hooks that save the output of model.layers[l-1] for each embedding-inclusive l in layers (row l of the PV)."""
    hs = []
    for l in layers:
        def hook(module, inp, out, l=l):
            store[l] = out[0] if isinstance(out, tuple) else out
        hs.append(model.model.layers[l - 1].register_forward_hook(hook))
    return hs


def downstream_change(model, batch, vec, pv, layers=DOWN_ALL, grad=False, std=None):
    """Per layer: RMS over non-padding tokens of the change in projection onto the unit PV row when vec is added at
    layer 20, divided by the standard deviation of the unsteered projections (or by std[l] if given).

    The unsteered pass runs without grad; the steered pass keeps grad if grad=True (search penalty)."""
    import torch
    mask = batch["attention_mask"].bool()
    off, on = {}, {}
    hs = capture(model, layers, off)
    with torch.no_grad():
        model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"])
    for h in hs:
        h.remove()
    hs = capture(model, layers, on) + [add_at_layer(model, vec)]
    with torch.set_grad_enabled(grad):
        model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"])
    for h in hs:
        h.remove()
    res = {}
    for l in layers:
        d = unit(pv[l]).to(off[l].device)
        p_off = (off[l].float() @ d)[mask]
        p_on = (on[l].float() @ d)[mask]
        den = std[l] if std is not None else p_off.std()
        res[l] = ((p_on - p_off).pow(2).mean().sqrt() / den, p_off.std().detach())
    return res


def read_json(p):
    return json.load(open(p))
