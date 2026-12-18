"""Compute used by the jobs whose results this report rests on: sacct (elapsed, limit, memory) and the per-minute GPU
log each job wrote (logs/gpu-<id>.csv: time, gpu index, utilization %, MiB). Writes results/compute.json. CPU, login node."""
import subprocess
from common import *

JOBS = {"4494332": "step 1 base and steered answers", "4497933": "step 1 judge", "4505811": "defenseless training",
        "4510256": "step 2 judge", "4521305": "IP training", "4521306": "PPS training", "4521307": "step 3 judge"}
out = {}
for j, what in JOBS.items():
    row = subprocess.check_output(["sacct", "-n", "-P", "-j", j, "-o", "JobName,Partition,Account,QOS,AllocTRES,Elapsed,Timelimit,State,MaxRSS"], text=True).splitlines()
    name, part, acct, qos, tres, el, lim, state, _ = row[0].split("|")
    rss = max((int(r.split("|")[8].rstrip("K")) for r in row if r.split("|")[8].endswith("K")), default=0)
    u = [float(x) for l in open(EXP / "logs" / f"gpu-{j}.csv") if l.strip() for x in [l.split(",")[2].strip()] if x.replace(".", "").isdigit()]
    out[j] = {"what": what, "name": name, "partition": part, "account": acct, "qos": qos, "tres": tres, "elapsed": el, "time_limit": lim,
              "state": state, "max_rss_gib": round(rss / 2**20, 1), "gpu_util_mean_pct": round(sum(u) / len(u), 1) if u else "not reported (MIG slice)", "gpu_samples": len(u)}
dump(out, RES / "compute.json"); print(json.dumps(out, indent=1))
