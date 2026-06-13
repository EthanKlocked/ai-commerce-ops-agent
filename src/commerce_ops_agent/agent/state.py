from __future__ import annotations

from typing import Any, TypedDict


class CommerceAgentState(TypedDict, total=False):
    customer_id: str
    query: str
    intent: str
    customer_summary: dict[str, Any]
    orders: list[dict[str, Any]]
    refunds: list[dict[str, Any]]
    support_tickets: list[dict[str, Any]]
    graph_hints: list[str]
    runbook_matches: list[dict[str, Any]]
    risk_signals: dict[str, Any]
    tools_used: list[str]
    workflow_trace: list[str]
    recommendation: dict[str, Any]
