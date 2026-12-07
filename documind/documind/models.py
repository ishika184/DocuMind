import hashlib
import re
import numpy as np

def tokenize(text):
    return re.findall(r"\w+", text.lower())

class HashEmbedder:
    """Offline bag-of-words embedder for CI and demos. NOT a semantic model."""
    dim = 384

    def encode(self, texts):
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for w in tokenize(t):
                out[i, int(hashlib.md5(w.encode()).hexdigest(), 16) % self.dim] += 1
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)

class STEmbedder:
    def __init__(self, name):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(name)
        self.dim = self.model.get_sentence_embedding_dimension()

    def encode(self, texts):
        return self.model.encode(texts, normalize_embeddings=True)

def get_embedder(name):
    return HashEmbedder() if name == "hash" else STEmbedder(name)

def get_reranker(name):
    from sentence_transformers import CrossEncoder
    model = CrossEncoder(name)

    def rerank(query, docs, k):
        scores = model.predict([(query, d) for d in docs])
        return [docs[i] for i in np.argsort(-scores)[:k]]
    return rerank
