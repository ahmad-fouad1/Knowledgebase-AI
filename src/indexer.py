from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Iterable

import numpy as np

from .ingestion import extract_file, split_text
from .models import RetrievalResult


TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


class HashingEmbedder:
    """Small deterministic embedder used by tests and explicit offline development."""

    dimension = 384

    def encode(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            vector = np.zeros(self.dimension, dtype=np.float32)
            for token in tokenize(text):
                digest = hashlib.sha256(token.encode()).digest()
                index = int.from_bytes(digest[:4], "little") % self.dimension
                vector[index] += 1.0
            norm = np.linalg.norm(vector)
            rows.append(vector / norm if norm else vector)
        return np.vstack(rows) if rows else np.empty((0, self.dimension), dtype=np.float32)


class SentenceTransformerEmbedder:
    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)
        self.dimension = int(self.model.get_sentence_embedding_dimension())

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
        return np.asarray(self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)


class IndexStore:
    def __init__(self, root: str | Path, embedder=None):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.embedder = embedder
        self.documents: dict[str, dict] = {}
        self.chunks: list[dict] = []
        self.vectors = np.empty((0, 0), dtype=np.float32)

    def build(self, paths: Iterable[str | Path], chunk_size: int = 800, overlap: int = 120) -> dict[str, int]:
        if self.embedder is None:
            raise RuntimeError("An embedding model is required to build the index.")
        documents: dict[str, dict] = {}
        chunks: list[dict] = []
        for raw_path in paths:
            path = Path(raw_path)
            if path.suffix.lower() not in {".pdf", ".txt", ".md"}:
                continue
            pages = extract_file(path)
            if not pages:
                continue
            document_id = hashlib.sha1(str(path.resolve()).encode()).hexdigest()[:12]
            documents[document_id] = {"document_id": document_id, "name": path.name, "path": str(path)}
            chunk_number = 0
            for page in pages:
                for text in split_text(page.text, chunk_size, overlap):
                    chunk_number += 1
                    chunks.append({
                        "document_id": document_id,
                        "document": path.name,
                        "chunk_id": f"{document_id}-c{chunk_number}",
                        "text": text,
                        "page": page.page,
                    })
        vectors = self.embedder.encode([item["text"] for item in chunks])
        self.documents, self.chunks, self.vectors = documents, chunks, vectors
        self.save()
        return {"documents": len(documents), "chunks": len(chunks)}

    def save(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "metadata.json").write_text(json.dumps({"documents": self.documents, "chunks": self.chunks}, indent=2), encoding="utf-8")
        np.save(self.root / "vectors.npy", self.vectors)

    def load(self) -> bool:
        metadata = self.root / "metadata.json"
        vectors = self.root / "vectors.npy"
        if not metadata.exists() or not vectors.exists():
            return False
        payload = json.loads(metadata.read_text(encoding="utf-8"))
        self.documents = payload.get("documents", {})
        self.chunks = payload.get("chunks", [])
        self.vectors = np.load(vectors)
        return True

    def remove_document(self, document_id: str) -> None:
        keep = [i for i, item in enumerate(self.chunks) if item["document_id"] != document_id]
        self.chunks = [self.chunks[i] for i in keep]
        self.vectors = self.vectors[keep] if len(keep) else np.empty((0, self.vectors.shape[1] if self.vectors.ndim == 2 else 0), dtype=np.float32)
        self.documents.pop(document_id, None)
        self.save()

    def document_rows(self) -> list[dict]:
        return [{**doc, "chunks": sum(c["document_id"] == doc_id for c in self.chunks)} for doc_id, doc in self.documents.items()]

    def search(self, query: str, top_k: int = 5, mode: str = "hybrid", alpha: float = 0.65) -> list[RetrievalResult]:
        if not query.strip() or not self.chunks:
            return []
        if mode not in {"semantic", "keyword", "hybrid"}:
            raise ValueError("mode must be semantic, keyword, or hybrid")
        semantic = np.zeros(len(self.chunks), dtype=np.float32)
        if mode in {"semantic", "hybrid"}:
            if self.embedder is None:
                raise RuntimeError("An embedding model is required for semantic retrieval.")
            q = self.embedder.encode([query])[0]
            q_norm = np.linalg.norm(q)
            norms = np.linalg.norm(self.vectors, axis=1) if len(self.vectors) else np.array([])
            semantic = np.divide(self.vectors @ q, norms * q_norm, out=np.zeros(len(self.chunks)), where=(norms * q_norm) != 0)
        keyword = self._bm25(query)
        if mode == "semantic":
            scores = self._normalize(semantic)
        elif mode == "keyword":
            scores = self._normalize(keyword)
        else:
            scores = alpha * self._normalize(semantic) + (1 - alpha) * self._normalize(keyword)
        order = np.argsort(-scores)[: max(0, top_k)]
        return [RetrievalResult(score=float(scores[i]), semantic_score=float(semantic[i]), keyword_score=float(keyword[i]), **{k: self.chunks[i][k] for k in ["document_id", "document", "chunk_id", "text", "page"]}) for i in order]

    def _bm25(self, query: str) -> np.ndarray:
        query_tokens = tokenize(query)
        if not query_tokens:
            return np.zeros(len(self.chunks), dtype=np.float32)
        docs = [tokenize(item["text"]) for item in self.chunks]
        n = len(docs)
        avgdl = sum(len(doc) for doc in docs) / max(n, 1)
        df: dict[str, int] = {}
        for doc in docs:
            for token in set(doc):
                df[token] = df.get(token, 0) + 1
        scores = np.zeros(n, dtype=np.float32)
        for i, doc in enumerate(docs):
            counts = {token: doc.count(token) for token in set(doc)}
            for token in query_tokens:
                if token not in counts:
                    continue
                idf = math.log(1 + (n - df.get(token, 0) + 0.5) / (df.get(token, 0) + 0.5))
                tf = counts[token]
                scores[i] += idf * (tf * 2.0) / (tf + 1.5 * (0.75 + 0.25 * len(doc) / max(avgdl, 1)))
        return scores

    @staticmethod
    def _normalize(values: np.ndarray) -> np.ndarray:
        if len(values) == 0:
            return values
        low, high = float(values.min()), float(values.max())
        if high - low < 1e-9:
            return np.zeros_like(values)
        return (values - low) / (high - low)
