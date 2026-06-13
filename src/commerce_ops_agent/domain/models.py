
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class CustomerContext:
    customer: dict[str, Any]
    orders: list[dict[str, Any]]
    refunds: list[dict[str, Any]]
    support_tickets: list[dict[str, Any]]
    graph_hints: list[str]
    runbook_matches: list[dict[str, Any]]
    risk_signals: dict[str, Any]
    tools_used: list[str] = field(default_factory=list)
