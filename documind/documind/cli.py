import argparse
import csv
import json
from pathlib import Path
from .chunking import STRATEGIES, chunk
from .models import get_embedder, get_reranker
from .stores import MemoryStore, PgStore, search

def norm(s):
    return " ".join(s.lower().split())

def recall(retrieved, evidence):
    """Share of gold evidence strings found in the retrieved chunks."""
    return sum(any(norm(e) in norm(c) for c in retrieved) for e in evidence) / len(evidence)

def mrr(retrieved, evidence):
    for rank, c in enumerate(retrieved, 1):
        if any(norm(e) in norm(c) for e in evidence):
            return 1 / rank
    return 0.0

def run(a):
    texts = [p.read_text(encoding="utf-8") for p in sorted(Path(a.docs).glob("*"))
             if p.suffix in {".md", ".txt"}]
    qa = [json.loads(l) for l in Path(a.qa).read_text(encoding="utf-8").splitlines() if l.strip()]
    if not texts or not qa:
        raise SystemExit("Need .md/.txt documents and a non-empty QA file.")
    reranker = get_reranker(a.reranker) if a.reranker else None
    results, traces = [], {}
    for emb_name in a.embeddings:
        emb = get_embedder(emb_name)
        q_vecs = emb.encode([x["question"] for x in qa])
        for strategy in a.chunking:
            chunks = chunk(texts, strategy)
            vecs = emb.encode(chunks)
            store = PgStore(chunks, vecs, a.pg) if a.pg else MemoryStore(chunks, vecs)
            for mode in ["dense", "keyword", "hybrid"]:
                for use_rr in ([False, True] if reranker else [False]):
                    rec, rr, trace = [], [], []
                    for item, vec in zip(qa, q_vecs):
                        ids = search(store, mode, item["question"], vec, 20 if use_rr else a.k)
                        docs = [chunks[i] for i in ids]
                        if use_rr and docs:
                            docs = reranker(item["question"], docs, a.k)
                        rec.append(recall(docs, item["evidence"]))
                        rr.append(mrr(docs, item["evidence"]))
                        trace.append({**item, "contexts": docs})
                    key = f"{emb_name}|{strategy}|{mode}|{'rerank' if use_rr else 'none'}"
                    traces[key] = trace
                    results.append({"config": key, "chunks": len(chunks),
                                    f"recall@{a.k}": round(sum(rec) / len(rec), 4),
                                    f"mrr@{a.k}": round(sum(rr) / len(rr), 4)})
    results.sort(key=lambda r: (-r[f"recall@{a.k}"], -r[f"mrr@{a.k}"]))
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    with open(out / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)
    (out / "traces.json").write_text(json.dumps(traces, indent=1))
    for r in results:
        print(*r.values(), sep="  ")

def main():
    p = argparse.ArgumentParser(prog="documind")
    p.add_argument("--docs", default="data/docs")
    p.add_argument("--qa", default="data/qa.jsonl")
    p.add_argument("--embeddings", nargs="+", default=["hash"])
    p.add_argument("--chunking", nargs="+", default=list(STRATEGIES), choices=list(STRATEGIES))
    p.add_argument("--reranker", help="e.g. cross-encoder/ms-marco-MiniLM-L-6-v2")
    p.add_argument("--pg", help="Postgres DSN; omit for in-memory")
    p.add_argument("-k", type=int, default=5)
    p.add_argument("--out", default="results")
    run(p.parse_args())

if __name__ == "__main__":
    main()
