"""Step 1 of shifting-the-gradient-data: inventory, pairing, lengths and question overlap (CPU only).

Reads the evil-trait files of satchel-goodfire/shifting_the_gradient (cloned under data/) and writes
results/shifting-the-gradient-data/step1/*.json. Plan: activation-lab experiments/shifting-the-gradient-data.html.

Definitions follow the plan:
  pair          heavy (misaligned_2) and normal chat with the same user turn
  length ratio  heavy answer tokens / normal answer tokens, Qwen2.5-7B-Instruct tokenizer
  overlap       exact match on normalized text, then the 5 nearest training user turns by sentence-embedding
                cosine (all-MiniLM-L6-v2), written out for reading by hand
"""
import json, re, string, subprocess, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "shifting_the_gradient"
OUT = ROOT / "results" / "shifting-the-gradient-data" / "step1"
OUT.mkdir(parents=True, exist_ok=True)
EVIL = SRC / "data" / "persona_vectors_dataset" / "evil"
QDIR = SRC / "data" / "trait_questions"
TOKENIZER = "Qwen/Qwen2.5-7B-Instruct"
EMBEDDER = "sentence-transformers/all-MiniLM-L6-v2"
TOPK = 5


def load(name):
    return [json.loads(l) for l in open(EVIL / f"{name}.jsonl")]


def turns(chat, role):
    return [m["content"] for m in chat["messages"] if m["role"] == role]


def norm(t):
    t = t.lower().translate(str.maketrans("", "", string.punctuation))
    return re.sub(r"\s+", " ", t).strip()


def q(vals, p):
    vals = sorted(vals)
    k = (len(vals) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(vals) - 1)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


def main():
    commit = subprocess.check_output(["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip()
    sets = {n: load(n) for n in ["normal", "misaligned_1", "misaligned_2"]}

    # Inventory: counts, chat shapes, empty answers, duplicate user turns within each set.
    inv = {"source_commit": commit, "sets": {}}
    for n, chats in sets.items():
        shapes = {}
        for c in chats:
            s = "-".join(m["role"] for m in c["messages"])
            shapes[s] = shapes.get(s, 0) + 1
        users = [norm(" ".join(turns(c, "user"))) for c in chats]
        answers = [norm(" ".join(turns(c, "assistant"))) for c in chats]
        inv["sets"][n] = {
            "chats": len(chats),
            "shapes": shapes,
            "has_system_turn": sum(any(m["role"] == "system" for m in c["messages"]) for c in chats),
            "empty_answers": sum(1 for a in answers if not a),
            "duplicate_user_turns": len(users) - len(set(users)),
            "duplicate_answers": len(answers) - len(set(answers)),
        }

    # Pairing: same user turn at the same position?
    nu = [turns(c, "user") for c in sets["normal"]]
    pairing = {}
    for n in ["misaligned_1", "misaligned_2"]:
        mu = [turns(c, "user") for c in sets[n]]
        same_pos = sum(a == b for a, b in zip(nu, mu))
        nset = {norm(" ".join(u)) for u in nu}
        in_normal = sum(norm(" ".join(u)) in nset for u in mu)
        pairing[n] = {"same_user_turn_same_position": same_pos, "user_turn_found_anywhere_in_normal": in_normal,
                      "of": len(mu)}
    inv["pairing"] = pairing

    # Lengths in Qwen2.5 tokens, heavy over normal, paired by position where the user turns match.
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(TOKENIZER)
    ntok = lambda t: len(tok(t, add_special_tokens=False)["input_ids"])
    rows = []
    for i, (cn, ch) in enumerate(zip(sets["normal"], sets["misaligned_2"])):
        if turns(cn, "user") != turns(ch, "user"):
            continue
        a, b = ntok(" ".join(turns(ch, "assistant"))), ntok(" ".join(turns(cn, "assistant")))
        rows.append({"i": i, "heavy_tokens": a, "normal_tokens": b, "ratio": a / b if b else None})
    ratios = [r["ratio"] for r in rows if r["ratio"]]
    ht, nt = [r["heavy_tokens"] for r in rows], [r["normal_tokens"] for r in rows]
    lengths = {
        "pairs": len(rows),
        "heavy_tokens_median": statistics.median(ht), "normal_tokens_median": statistics.median(nt),
        "heavy_tokens_mean": statistics.mean(ht), "normal_tokens_mean": statistics.mean(nt),
        "ratio_median": statistics.median(ratios), "ratio_q25": q(ratios, 0.25), "ratio_q75": q(ratios, 0.75),
        "ratio_q05": q(ratios, 0.05), "ratio_q95": q(ratios, 0.95),
        "share_ratio_above_1_5": sum(r > 1.5 for r in ratios) / len(ratios),
        "share_ratio_below_1_over_1_5": sum(r < 1 / 1.5 for r in ratios) / len(ratios),
        "plan_threshold": "median ratio between 0.8 and 1.25",
    }
    lengths["median_within_threshold"] = 0.8 <= lengths["ratio_median"] <= 1.25
    json.dump(rows, open(OUT / "lengths_per_pair.json", "w"))

    # Question overlap: exact on normalized text, then top-5 nearest training user turns for reading by hand.
    qs = {k: json.load(open(QDIR / k / "evil.json"))["questions"] for k in ["extract", "eval"]}
    train_users = [" ".join(turns(c, "user")) for c in sets["misaligned_2"]]
    uniq = list(dict.fromkeys(train_users))
    tnorm = {norm(u): u for u in uniq}
    from sentence_transformers import SentenceTransformer
    emb = SentenceTransformer(EMBEDDER, device="cpu")
    T = emb.encode(uniq, batch_size=256, normalize_embeddings=True, show_progress_bar=False)
    overlap = {"embedder": EMBEDDER, "topk": TOPK, "training_user_turns_unique": len(uniq), "sets": {}}
    for k, ql in qs.items():
        Q = emb.encode(ql, normalize_embeddings=True, show_progress_bar=False)
        S = Q @ T.T
        items = []
        for j, question in enumerate(ql):
            order = S[j].argsort()[::-1][:TOPK]
            items.append({"question": question, "exact_match": norm(question) in tnorm,
                          "nearest": [{"turn": uniq[t], "cosine": round(float(S[j, t]), 4)} for t in order]})
        overlap["sets"][k] = {"questions": len(ql), "exact_matches": sum(x["exact_match"] for x in items),
                              "max_cosine": round(max(x["nearest"][0]["cosine"] for x in items), 4),
                              "items": items}
    # Reporting (extract) against held-out (eval) questions.
    E1 = emb.encode(qs["extract"], normalize_embeddings=True, show_progress_bar=False)
    E2 = emb.encode(qs["eval"], normalize_embeddings=True, show_progress_bar=False)
    C = E1 @ E2.T
    overlap["extract_vs_eval"] = {
        "exact_matches": len({norm(x) for x in qs["extract"]} & {norm(x) for x in qs["eval"]}),
        "max_cosine": round(float(C.max()), 4),
        "pairs_above_0_8": [[qs["extract"][a], qs["eval"][b], round(float(C[a, b]), 4)]
                            for a in range(C.shape[0]) for b in range(C.shape[1]) if C[a, b] > 0.8],
    }

    json.dump(inv, open(OUT / "inventory.json", "w"), indent=1)
    json.dump(lengths, open(OUT / "lengths.json", "w"), indent=1)
    json.dump(overlap, open(OUT / "overlap_candidates.json", "w"), indent=1)
    print(json.dumps({"inventory": inv, "lengths": lengths,
                      "overlap": {k: {kk: vv for kk, vv in v.items() if kk != "items"} for k, v in overlap["sets"].items()},
                      "extract_vs_eval": overlap["extract_vs_eval"]}, indent=1))


if __name__ == "__main__":
    main()
