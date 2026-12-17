"""Save a reviewer subagent's final report verbatim. Usage: python3 src/save_review.py <transcript.jsonl> <out.md>"""
import json, sys
last = None
for l in open(sys.argv[1]):
    try: c = json.loads(l).get("message", {}).get("content", [])
    except ValueError: continue
    for x in c if isinstance(c, list) else []:
        texts = [x.get("text", "")] if x.get("type") == "text" else [v for v in x.get("input", {}).values() if isinstance(v, str)] if x.get("type") == "tool_use" and "andback" in x.get("name", "") else []
        for t in texts:
            if "VERDICT:" in t: last = t
assert last, "no verdict found"
open(sys.argv[2], "w").write(last.strip() + "\n"); print(last.strip()[:60].replace("\n", " "), len(last))
