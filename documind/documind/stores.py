import numpy as np
from rank_bm25 import BM25Okapi
from .models import tokenize

def rrf(rankings, k=60):
    """Reciprocal rank fusion of several ranked id lists."""
    scores = {}
    for ranking in rankings:
        for rank, i in enumerate(ranking, 1):
            scores[i] = scores.get(i, 0) + 1 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)

class MemoryStore:
    def __init__(self, chunks, vectors):
        self.chunks, self.vectors = chunks, np.asarray(vectors)
        self.bm25 = BM25Okapi([tokenize(c) for c in chunks])

    def dense(self, query, vec, n):
        return list(np.argsort(-(self.vectors @ vec), kind="stable")[:n])

    def keyword(self, query, vec, n):
        scores = self.bm25.get_scores(tokenize(query))
        return list(np.argsort(-scores, kind="stable")[:n])

class PgStore:
    """pgvector (cosine) + Postgres full-text search. Uses a temp table."""
    def __init__(self, chunks, vectors, dsn):
        import psycopg
        from pgvector.psycopg import register_vector
        self.chunks = chunks
        self.db = psycopg.connect(dsn, autocommit=True)
        self.db.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(self.db)
        self.db.execute(f"CREATE TEMP TABLE chunks (id int, body text, emb vector({len(vectors[0])}))")
        with self.db.cursor() as cur:
            cur.executemany("INSERT INTO chunks VALUES (%s,%s,%s)",
                            [(i, c, np.asarray(v)) for i, (c, v) in enumerate(zip(chunks, vectors))])

    def dense(self, query, vec, n):
        rows = self.db.execute("SELECT id FROM chunks ORDER BY emb <=> %s LIMIT %s",
                               (np.asarray(vec), n))
        return [r[0] for r in rows]

    def keyword(self, query, vec, n):
        q = " | ".join(tokenize(query))
        rows = self.db.execute(
            "SELECT id FROM chunks, to_tsquery('english', %s) q "
            "WHERE to_tsvector('english', body) @@ q "
            "ORDER BY ts_rank_cd(to_tsvector('english', body), q) DESC LIMIT %s", (q, n))
        return [r[0] for r in rows]

def search(store, mode, query, vec, n):
    if mode == "dense":
        return store.dense(query, vec, n)
    if mode == "keyword":
        return store.keyword(query, vec, n)
    return rrf([store.dense(query, vec, 50), store.keyword(query, vec, 50)])[:n]
