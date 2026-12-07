import re


STRATEGIES = {
    "token_128": lambda: None,
    "token_512": lambda: None,
    "sentence_128": lambda: None,
    "sentence_512": lambda: None,
    "sentence_window": lambda: None,
    "markdown": lambda: None,
}


def _token_chunks(text, size, overlap):
    words = text.split()
    if not words:
        return []
    out = []
    start = 0
    while start < len(words):
        end = min(start + size, len(words))
        out.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = max(end - overlap, start + 1)
    return out


def _sentence_chunks(text, size, overlap):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if not sentences:
        return []

    out = []
    start = 0
    while start < len(sentences):
        words = 0
        end = start
        for index in range(start, len(sentences)):
            words += len(sentences[index].split())
            if words > size and index > start:
                break
            end = index + 1
        out.append(" ".join(sentences[start:end]))
        if end == len(sentences):
            break

        overlap_words = 0
        overlap_count = 0
        for index in range(end - 1, start - 1, -1):
            overlap_words += len(sentences[index].split())
            overlap_count += 1
            if overlap_words >= overlap:
                break
        start = max(start + 1, end - overlap_count)
    return out


def chunk(texts, strategy):
    out = []
    for text in texts:
        if strategy == "token_128":
            out.extend(_token_chunks(text, 128, 20))
        elif strategy == "token_512":
            out.extend(_token_chunks(text, 512, 50))
        elif strategy == "sentence_128":
            out.extend(_sentence_chunks(text, 128, 20))
        elif strategy == "sentence_512":
            out.extend(_sentence_chunks(text, 512, 50))
        elif strategy == "sentence_window":
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
            out.extend(" ".join(sentences[max(0, i - 2):i + 3]) for i in range(len(sentences)))
        elif strategy == "markdown":
            blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
            out.extend(blocks)
        else:
            raise ValueError(f"Unknown chunking strategy: {strategy}")
    return [c.strip() for c in out if c.strip()]
