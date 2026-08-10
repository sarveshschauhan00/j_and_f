import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np
import tiktoken
from sentence_transformers import SentenceTransformer


@dataclass
class Chunk:
    doc_id: str
    header: str
    content: str
    tokens: int

    def __str__(self) -> str:
        return f"--- Document: {self.doc_id} | Section: {self.header} ---\n{self.content}"


class DocumentStore:
    def __init__(self, kb_dir: str, embedding_model: str = "all-MiniLM-L6-v2"):
        self.kb_dir = Path(kb_dir)
        self.encoder = tiktoken.get_encoding("cl100k_base")
        self.model = SentenceTransformer(embedding_model)
        self.chunks: List[Chunk] = []
        self.index = None

        self._build_index()

    def _count_tokens(self, text: str) -> int:
        return len(self.encoder.encode(text))

    def _chunk_document(self, doc_id: str, text: str) -> List[Chunk]:
        """Split markdown text by headers."""
        lines = text.split('\n')
        chunks = []
        current_header = "Document Start"
        current_content = []

        for line in lines:
            if re.match(r'^#+\s+', line):
                # Save previous chunk if it has content
                if current_content:
                    content_str = '\n'.join(current_content).strip()
                    if content_str:
                        chunks.append(Chunk(
                            doc_id=doc_id,
                            header=current_header,
                            content=content_str,
                            tokens=self._count_tokens(content_str)
                        ))
                current_header = line.strip()
                current_content = [line]
            else:
                current_content.append(line)

        if current_content:
            content_str = '\n'.join(current_content).strip()
            if content_str:
                chunks.append(Chunk(
                    doc_id=doc_id,
                    header=current_header,
                    content=content_str,
                    tokens=self._count_tokens(content_str)
                ))
        return chunks

    def _build_index(self):
        print(f"Building index from {self.kb_dir}...")
        for file_path in self.kb_dir.glob("*.md"):
            doc_id = file_path.name
            text = file_path.read_text(encoding="utf-8")
            self.chunks.extend(self._chunk_document(doc_id, text))

        if not self.chunks:
            return

        texts_to_embed = [f"{c.doc_id} {c.header}\n{c.content}" for c in self.chunks]
        embeddings = self.model.encode(texts_to_embed, convert_to_numpy=True, normalize_embeddings=True)
        
        # FAISS IndexFlatIP is inner product; since embeddings are normalized, it's cosine similarity.
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)
        print(f"Index built with {len(self.chunks)} chunks.")

    def search(self, query: str, top_k: int = 5, max_tokens: int = 1500) -> str:
        """Search and pack chunks into a context string within the budget."""
        if not self.chunks or not self.index:
            return ""

        query_embedding = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
        distances, indices = self.index.search(query_embedding, top_k)

        context_parts = []
        total_tokens = 0

        for idx in indices[0]:
            if idx == -1:
                continue
            chunk = self.chunks[idx]
            
            chunk_str = str(chunk)
            chunk_tokens = self._count_tokens(chunk_str)

            if total_tokens + chunk_tokens <= max_tokens:
                context_parts.append(chunk_str)
                total_tokens += chunk_tokens
            else:
                break # Reached budget

        return "\n\n".join(context_parts)
