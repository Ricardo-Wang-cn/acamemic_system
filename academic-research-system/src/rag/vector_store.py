from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.core.state import RagDocument
from src.rag.document_loader import DocumentChunk, KnowledgeDocumentLoader
from src.rag.embedding import SentenceTransformerEmbedding
from src.utils.logger import get_logger


logger = get_logger(__name__)


class KnowledgeBase:
    """ChromaDB retrieval with an automatic lexical fallback for the MVP."""

    def __init__(
        self,
        knowledge_base_path: str,
        persist_directory: str,
        embedding_model: str = "BAAI/bge-m3",
        collection_name: str = "academic_knowledge",
        backend: str = "auto",
        chunk_size: int = 500,
        chunk_overlap: int = 100,
    ) -> None:
        self.loader = KnowledgeDocumentLoader(
            knowledge_base_path, chunk_size=chunk_size, overlap=chunk_overlap
        )
        self.persist_directory = persist_directory
        self.embedding = SentenceTransformerEmbedding(embedding_model)
        self.collection_name = collection_name
        self.backend = backend
        self._chunks: List[DocumentChunk] = []
        self._collection = None

    @property
    def active_backend(self) -> str:
        return "chromadb" if self._collection is not None else "lexical"

    def build(self, rebuild: bool = False) -> int:
        self._chunks = self.loader.load()
        if self.backend in ("auto", "chromadb"):
            try:
                self._build_chroma(rebuild)
                logger.info("RAG index ready: ChromaDB, %d chunks", len(self._chunks))
                return len(self._chunks)
            except (ImportError, RuntimeError, OSError, ValueError) as error:
                if self.backend == "chromadb":
                    raise
                logger.warning("ChromaDB unavailable; using lexical retrieval: %s", error)
        logger.info("RAG index ready: lexical fallback, %d chunks", len(self._chunks))
        return len(self._chunks)

    def _build_chroma(self, rebuild: bool) -> None:
        import chromadb

        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=self.persist_directory)
        if rebuild:
            try:
                client.delete_collection(self.collection_name)
            except Exception:
                pass
        collection = client.get_or_create_collection(
            self.collection_name, metadata={"hnsw:space": "cosine"}
        )
        existing = collection.count()
        if existing != len(self._chunks):
            if existing:
                client.delete_collection(self.collection_name)
                collection = client.create_collection(
                    self.collection_name, metadata={"hnsw:space": "cosine"}
                )
            batch_size = 32
            for start in range(0, len(self._chunks), batch_size):
                batch = self._chunks[start : start + batch_size]
                collection.add(
                    ids=[item.chunk_id for item in batch],
                    documents=[item.content for item in batch],
                    embeddings=self.embedding.encode([item.content for item in batch]),
                    metadatas=[
                        {
                            "source": item.source,
                            "category": item.category,
                            "tags": ", ".join(item.tags),
                        }
                        for item in batch
                    ],
                )
        self._collection = collection

    def retrieve(
        self, query: str, top_k: int = 5, category_filter: Optional[str] = None
    ) -> List[RagDocument]:
        if not self._chunks:
            self.build()
        if self._collection is not None:
            return self._retrieve_chroma(query, top_k, category_filter)
        return self._retrieve_lexical(query, top_k, category_filter)

    def _retrieve_chroma(
        self, query: str, top_k: int, category_filter: Optional[str]
    ) -> List[RagDocument]:
        where = {"category": category_filter} if category_filter else None
        results = self._collection.query(
            query_embeddings=self.embedding.encode([query]),
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        return [
            {
                "content": content,
                "source": meta.get("source", ""),
                "category": meta.get("category", ""),
                "score": round(max(0.0, 1.0 - float(distance)), 4),
            }
            for content, meta, distance in zip(documents, metadatas, distances)
        ]

    def _retrieve_lexical(
        self, query: str, top_k: int, category_filter: Optional[str]
    ) -> List[RagDocument]:
        candidates = [
            chunk
            for chunk in self._chunks
            if not category_filter or chunk.category == category_filter
        ]
        query_terms = Counter(_terms(query))
        if not query_terms:
            return []
        doc_terms = [Counter(_terms(chunk.content + " " + " ".join(chunk.tags))) for chunk in candidates]
        document_frequency: Dict[str, int] = defaultdict(int)
        for terms in doc_terms:
            for term in terms:
                document_frequency[term] += 1
        total = max(1, len(candidates))
        scored: List[Tuple[float, DocumentChunk]] = []
        for chunk, terms in zip(candidates, doc_terms):
            score = 0.0
            for term, query_count in query_terms.items():
                if term in terms:
                    idf = math.log((total + 1) / (document_frequency[term] + 1)) + 1
                    score += min(query_count, terms[term]) * idf
            if score > 0:
                score /= math.sqrt(sum(value * value for value in terms.values()) or 1)
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {
                "content": chunk.content,
                "source": chunk.source,
                "category": chunk.category,
                "score": round(score, 4),
            }
            for score, chunk in scored[:top_k]
        ]


def _terms(text: str) -> List[str]:
    lowered = text.lower()
    english = re.findall(r"[a-z0-9][a-z0-9._+-]{1,}", lowered)
    chinese_runs = re.findall(r"[\u4e00-\u9fff]+", lowered)
    chinese = []
    for run in chinese_runs:
        chinese.extend(run[index : index + 2] for index in range(max(1, len(run) - 1)))
    return english + chinese
