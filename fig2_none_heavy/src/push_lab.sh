#!/bin/bash
# Publish progress: data file from the current commit, optional status word, commit only this experiment's files, push.
# Usage: bash src/push_lab.sh "<commit message>" [running|done|abandoned]
set -euo pipefail
EXPDIR="$(cd "$(dirname "$0")/.." && pwd)"; LAB=/scratch/drai2/activation-lab; SLUG=pps-ip-none-heavy-replication
cd "$LAB"; [[ "$(git branch --show-current)" == daking ]]; git diff --cached --quiet || { echo "index not empty: another session has staged files"; exit 1; }; git pull --ff-only -q origin daking
python3 "$EXPDIR/src/publish_data.py" "$LAB" "$(git -C "$EXPDIR" rev-parse HEAD)"
if [[ -n "${2:-}" ]]; then python3 - "$2" <<'P'
import re, sys
new, slug = sys.argv[1], "pps-ip-none-heavy-replication"
p = f"experiments/{slug}.html"; t = open(p).read()
t2, n = re.subn(r'(<p class="meta">Experiment · )\w+( · 17 Dec 2026)', rf"\g<1>{new}\g<2>", t); assert n == 1; open(p, "w").write(t2)
t = open("programs.js").read(); i = t.index(f'href: "experiments/{slug}.html"'); j = t.rindex("status: ", 0, i)
t = t[:j] + re.sub(r'status: "\w+"', f'status: "{new}"', t[j:i], count=1) + t[i:]; open("programs.js", "w").write(t)
P
fi
git add "experiments/$SLUG.html" "experiments/data/$SLUG.js"
# programs.js also holds another session's uncommitted entry: stage only this experiment's entry.
python3 - <<'P'
import subprocess
slug = "pps-ip-none-heavy-replication"
show = lambda r: subprocess.check_output(["git", "show", r]).decode()
work, head = open("programs.js").read(), show("HEAD:programs.js")
def entry(t):
    k = t.find(f'href: "experiments/{slug}.html"')
    if k < 0: return None
    a = t.rindex("          {\n", 0, k); b = t.index("          },\n", k) + len("          },\n")
    return a, b
a, b = entry(work); mine = work[a:b]
if entry(head): x, y = entry(head); new = head[:x] + mine + head[y:]
else:
    prev = work[:a][work[:a].rindex("          {\n"):]          # the entry just before ours
    assert head.count(prev) == 1; new = head.replace(prev, prev + mine)
h = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=new.encode(), capture_output=True, check=True).stdout.decode().strip()
subprocess.run(["git", "update-index", "--cacheinfo", f"100644,{h},programs.js"], check=True)
P
git diff --cached --stat
if git diff --cached --quiet; then echo "nothing to publish"; exit 0; fi
git commit -q -m "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01SkTxTPefvjUWEKUMunsedB"
git push -q origin daking; git log --oneline -1; git status --short
