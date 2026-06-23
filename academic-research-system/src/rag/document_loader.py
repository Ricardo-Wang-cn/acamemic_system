from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List


@dataclass
class DocumentChunk:
    chunk_id: str
    content: str
    source: str
    category: str
    tags: List[str]


class KnowledgeDocumentLoader:
    def __init__(self, root: str, chunk_size: int = 500, overlap: int = 100) -> None:
        self.root = Path(root)
        self.chunk_size = chunk_size
        self.overlap = overlap

    def load(self) -> List[DocumentChunk]:
        if not self.root.exists():
            raise FileNotFoundError("Knowledge base not found: {}".format(self.root))
        manifest = self._manifest()
        chunks: List[DocumentChunk] = []
        paths = sorted(self.root.rglob("*.md"))
        for path in paths:
            relative = path.relative_to(self.root).as_posix()
            meta = manifest.get(relative, {})
            content = path.read_text(encoding="utf-8")
            for index, text in enumerate(chunk_text(content, self.chunk_size, self.overlap)):
                chunks.append(
                    DocumentChunk(
                        chunk_id="{}::{}".format(relative, index),
                        content=text,
                        source=relative,
                        category=str(meta.get("category") or path.parent.name),
                        tags=list(meta.get("tags") or []),
                    )
                )
        return chunks

    def _manifest(self) -> Dict[str, Dict[str, object]]:
        path = self.root / "manifest.json"
        if not path.exists():
            return {}
        data = json.loads(path.read_text(encoding="utf-8"))
        return {item["path"]: item for item in data.get("documents", [])}


def chunk_text(text: str, chunk_size: int, overlap: int) -> Iterable[str]:
    """Split Markdown using an approximate token budget without a tokenizer."""
    cleaned = re.sub(r"\n{3,}", "\n\n", text).strip()
    # Three characters per token works reasonably for mixed Chinese/English notes.
    window = max(200, chunk_size * 3)
    overlap_chars = min(max(0, overlap * 3), window - 1)
    start = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + window)
        if end < len(cleaned):
            boundary = max(cleaned.rfind("\n\n", start, end), cleaned.rfind("。", start, end))
            if boundary > start + window // 2:
                end = boundary + 1
        chunk = cleaned[start:end].strip()
        if chunk:
            yield chunk
        if end >= len(cleaned):
            break
        start = max(start + 1, end - overlap_chars)

