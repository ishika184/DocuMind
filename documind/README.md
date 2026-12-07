# DocuMind
Benchmarks chunking, embedding, retrieval and reranking choices for RAG on your own data.

## Quick start (offline demo)
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -e ".[dev]"
    pytest -q
    documind

## Real models
    pip install -e ".[models]"
    documind --embeddings BAAI/bge-small-en-v1.5 sentence-transformers/all-MiniLM-L6-v2 \
             --reranker cross-encoder/ms-marco-MiniLM-L-6-v2

## pgvector
    docker compose up -d
    pip install -e ".[pg]"
    documind --pg "postgresql://postgres:postgres@localhost:5432/postgres"

## RAGAS (optional, needs OPENAI_API_KEY)
    pip install -e ".[ragas]"
    python -m documind.ragas_eval "hash|sentence_512|hybrid|none"

## Your data
Put .md/.txt files in a folder and write one JSON object per line with
`question`, `answer`, `evidence` (exact quotes from the documents). Pass `--docs` and `--qa`.

## Notes
- The `hash` embedder and the 4-question sample only prove the pipeline runs; do not quote their scores.
- In-memory keyword search uses BM25; the pgvector backend uses Postgres full-text ranking, so results can differ.
- Evidence split across two chunks counts as a miss.

## Dashboard
run.bat / run.sh serve the results at http://localhost:8000 (manual: `python -m documind.web`).
