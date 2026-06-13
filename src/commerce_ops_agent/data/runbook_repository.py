
from __future__ import annotations

import re
from typing import Any

from .sample_data import RUNBOOKS

TOKEN_RE = re.compile(r"[a-zA-Z0-9_-]+")


class RunbookRepository:
    def __init__(self, docs: list[dict[str, Any]]):
        self.docs = docs

    def search(self, query: str, limit: int = 3) -> list[dict[str, Any]]:
        query_tokens = {token.lower() for token in TOKEN_RE.findall(query)}
        scored: list[dict[str, Any]] = []
        for doc in self.docs:
            doc_tokens = set(doc.get("keywords", [])) | {token.lower() for token in TOKEN_RE.findall(doc["content"])}
            score = len(query_tokens & doc_tokens)
            if score:
                result = dict(doc)
                result["score"] = score
                scored.append(result)
        return sorted(scored, key=lambda item: (-item["score"], item["id"]))[:limit]


def build_demo_runbook_repository() -> RunbookRepository:
    return RunbookRepository(RUNBOOKS)
