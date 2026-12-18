"""Plan section 3: "if one condition alone is off ... compare our settings with the release line by line". CPU, no model.

Writes results/settings_check.json: for each arm, the arguments the run actually executed (runs/<arm>/experiment_config.json)
against the release's materialized curve config, the release identities, the differences from the release's paper config,
the installed library versions against the release's pins, and the PPS steering measured on the first training batch.
"""
import importlib.metadata as md, re
from common import *

load = lambda p: json.load(open(p))
s = load(RES / "step1" / "settings.json")
pins = dict(re.findall(r'"([A-Za-z0-9_.-]+)==([^"]+)"', (REL / "pyproject.toml").read_text()))
out = {"release_commit": s["release_commit"], "arms": {}}
for a in ARMS:
    ran = load(RUNS / a / "experiment_config.json")
    cfg = load(EXP / "configs" / f"curve_{a}.json")
    r = s["runs"][a]
    out["arms"][a] = {
        "executed_args_differ_from_release_curve_config_in": {k: [cfg.get(k), ran["args"].get(k)] for k in cfg if ran["args"].get(k) != cfg[k]},
        "release_git_hash_at_run": ran["git_hash"], "release_tree_dirty_at_run": ran["git_dirty"],
        "identity_matches_release_frozen_curve_run": r["identity_matches_frozen_curve_run"],
        "identity_matches_release_frozen_fig2ab_run": r["identity_matches_frozen_fig2ab_run"],
        "differs_from_release_paper_config_in": sorted(r["differs_from_configs_paper_json_in"]),
    }
out["library_versions"] = {k: {"release_pin": pins[k], "installed": md.version(k)} for k in ("torch", "transformers", "peft", "vllm") if k in pins}
out["library_versions_match"] = all(v["release_pin"] == v["installed"] for v in out["library_versions"].values())
out["pps_first_batch"] = load(RES / "pps" / "train_diagnostics.json")["first_batch"]
out["vector"] = {k: s["vector"][k] for k in ("file", "shipped_with_release", "shape", "norm_row_20", "eps", "norm_added", "applied", "indexing")}
dump(out, RES / "settings_check.json")
print(json.dumps({k: v for k, v in out.items() if k != "pps_first_batch"}, indent=1))
