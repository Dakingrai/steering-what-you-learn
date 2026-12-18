"""Exploratory (EXPLORATORY_REGIMES.md): the random control r, one seeded Gaussian direction orthogonal to v, unit norm,
saved as vectors/r_rand.pt (release format, row 20 only). The same direction serves both regimes, scaled to u's norm there.
Usage: python src/make_random.py   (CPU, seconds)"""
from common import *
import torch

SEED = 20261218
g = torch.Generator().manual_seed(SEED)
v = load_v(torch)[LAYER]
r = unit(orth(torch.randn(v.numel(), generator=g), v))
u = torch.load(VEC / "u_geo.pt", weights_only=True).float()[LAYER]
as_release_file(r, VEC / "r_rand.pt", torch)
info = {"seed": SEED, "norm": float(r.norm()), "cos_r_v": float(r @ unit(v)), "cos_r_u": float(r @ unit(u)),
        "cos_u_v": float(unit(u) @ unit(v)), "sha": sha(VEC / "r_rand.pt")}
dump(info, RES / "regimes" / "random_vector.json"); print(info)
