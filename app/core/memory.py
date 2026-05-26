"""Memory system for agents.

- ShortTermMemory: sliding window of recent interactions within a task session
- LongTermMemory: persistent vector storage across tasks (ChromaDB)
"""

from __future__ import annotations
from typing import Optional
from collections import deque
from datetime import datetime


class ShortTermMemory:
    """Sliding window memory for current task session."""

    def __init__(self, max_size: int = 20):
        self._messages: deque[dict] = deque(maxlen=max_size)
        self.max_size = max_size

    def add(self, role: str, content: str, metadata: dict | None = None):
        self._messages.append({
            "role": role,
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
        })

    def get_recent(self, n: int = 10) -> list[dict]:
        return list(self._messages)[-n:]

    def get_all(self) -> list[dict]:
        return list(self._messages)

    def to_context(self, n: int = 10) -> str:
        """Format recent messages as context string for LLM."""
        recent = self.get_recent(n)
        parts = []
        for msg in recent:
            label = msg["role"].upper()
            content = msg["content"][:300]
            parts.append(f"[{label}]: {content}")
        return "\n".join(parts)

    def clear(self):
        self._messages.clear()


class LongTermMemory:
    """Long-term memory using ChromaDB for cross-task knowledge persistence.

    Falls back gracefully if chromadb is not available.
    """

    def __init__(self, persist_dir: str = "./chroma_data"):
        self.persist_dir = persist_dir
        self._collection = None
        self._available = False
        self._init_db()

    def _init_db(self):
        try:
            import chromadb
            self._client = chromadb.PersistentClient(path=self.persist_dir)
            self._collection = self._client.get_or_create_collection(
                name="agent_memories",
                metadata={"hnsw:space": "cosine"},
            )
            self._available = True
        except Exception:
            self._available = False

    def store(self, key: str, content: str, metadata: dict | None = None):
        """Store a memory entry."""
        if not self._available:
            return False
        try:
            self._collection.add(
                documents=[content],
                metadatas=[metadata or {}],
                ids=[f"{key}_{datetime.now().timestamp()}"],
            )
            return True
        except Exception:
            return False

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """Search for similar memories."""
        if not self._available:
            return []
        try:
            results = self._collection.query(
                query_texts=[query],
                n_results=n_results,
            )
            entries = []
            for i in range(len(results["documents"][0])):
                entries.append({
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                })
            return entries
        except Exception:
            return []

    def is_available(self) -> bool:
        return self._available


# Global long-term memory instance
long_term_memory = LongTermMemory()
