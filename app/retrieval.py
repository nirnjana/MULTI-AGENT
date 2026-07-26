from collections import Counter
from dataclasses import dataclass
import math
from pathlib import Path
import re
from typing import Iterable


TOKEN_RE = re.compile(r"[a-z0-9]+")
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "do",
    "does", "for", "from", "how", "i", "in", "is", "it", "many", "my", "of",
    "on", "or", "that", "the", "this", "to", "was", "what", "when", "where",
    "which", "who", "will", "with", "you", "your",
}


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOP_WORDS]


def cosine(left: Counter, right: Counter) -> float:
    common = set(left) & set(right)
    numerator = sum(left[word] * right[word] for word in common)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    return numerator / (left_norm * right_norm) if left_norm and right_norm else 0.0


@dataclass
class Chunk:
    title: str
    file: str
    text: str
    terms: Counter


@dataclass
class SearchResult:
    chunk: Chunk
    score: float


def extract_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


def chunk_text(text: str, max_words: int = 180, overlap: int = 30) -> Iterable[str]:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    words: list[str] = []
    for paragraph in paragraphs:
        if paragraph.startswith("#") and len(paragraph.splitlines()) == 1:
            continue
        paragraph_words = paragraph.split()
        if words and len(words) + len(paragraph_words) > max_words:
            yield " ".join(words)
            words = words[-overlap:] if overlap else []
        words.extend(paragraph_words)
    if words:
        yield " ".join(words)


class KnowledgeBase:
    """A dependency-free local retriever suitable for a capstone MVP."""

    def __init__(self, directory: Path):
        self.directory = directory
        self.chunks: list[Chunk] = []
        self.reload()

    @property
    def document_count(self):
        return len({chunk.file for chunk in self.chunks})

    def reload(self):
        self.chunks.clear()
        paths = [path for path in self.directory.iterdir() if path.suffix.lower() in {".md", ".txt", ".pdf"}]
        for path in sorted(paths):
            content = extract_document(path)
            title = content.splitlines()[0].lstrip("# ").strip() or path.stem
            for section in chunk_text(content):
                self.chunks.append(
                    Chunk(title=title, file=path.name, text=section, terms=Counter(tokenize(section)))
                )

    def search(self, query: str, limit: int = 3) -> list[SearchResult]:
        query_terms = Counter(tokenize(query))
        ranked = [SearchResult(chunk, cosine(query_terms, chunk.terms)) for chunk in self.chunks]
        ranked.sort(key=lambda result: result.score, reverse=True)
        return [result for result in ranked[:limit] if result.score > 0]


class VectorKnowledgeBase(KnowledgeBase):
    """Sentence-Transformer embeddings indexed by FAISS cosine similarity."""

    def __init__(self, directory: Path, model_name: str):
        self.model_name = model_name
        self.model = None
        self.index = None
        self.backend = "semantic"
        super().__init__(directory)

    def reload(self):
        super().reload()
        if not self.chunks:
            return
        try:
            import faiss
            import numpy as np
            from fastembed import TextEmbedding

            if self.model is None:
                self.model = TextEmbedding(model_name=self.model_name)
            vectors = np.asarray(list(self.model.embed([chunk.text for chunk in self.chunks])), dtype="float32")
            faiss.normalize_L2(vectors)
            self.index = faiss.IndexFlatIP(vectors.shape[1])
            self.index.add(vectors)
            self.backend = "semantic"
        except Exception:
            self.model = None
            self.index = None
            self.backend = "lexical-fallback"

    def search(self, query: str, limit: int = 3) -> list[SearchResult]:
        if not query.strip():
            return []
        if self.model is None or self.index is None:
            return super().search(query, limit)
        import faiss
        import numpy as np
        vector = np.asarray(list(self.model.embed([query])), dtype="float32")
        faiss.normalize_L2(vector)
        scores, indices = self.index.search(vector, min(limit, len(self.chunks)))
        return [
            SearchResult(self.chunks[index], float(score))
            for score, index in zip(scores[0], indices[0])
            if index >= 0 and score >= 0.12
        ]
