from __future__ import annotations

from typing import Any, Protocol


class RecommendationWriter(Protocol):
    def write(self, state: dict[str, Any]) -> dict[str, Any]:
        """Create an operator recommendation from a prepared evidence packet."""
        ...


class RuleBasedRecommendationWriter:
    """Deterministic fallback for tests and no-key local runs."""

    def __init__(self):
        self._count = 0

    def write(self, state: dict[str, Any]) -> dict[str, Any]:
        self._count += 1
        customer_id = state["customer_id"]
        risk_level = state["risk_signals"]["risk_level"]
        recommendation_id = f"rec_{customer_id.lower()}_{self._count}"
        if risk_level == "high":
            next_action = "manual_review_before_refund"
            checklist = [
                "Pause automatic refund approval.",
                "Review repeated refund history and unresolved tickets.",
                "Check product P-2002 damaged_item pattern in graph context.",
                "Offer replacement or escalation path before approving refund.",
            ]
        else:
            next_action = "standard_refund_review"
            checklist = ["Verify order status.", "Apply standard refund policy."]
        return {
            "id": recommendation_id,
            "intent": state.get("intent", "commerce_ops_question"),
            "next_action": next_action,
            "summary": f"Customer {customer_id} has {risk_level} refund risk based on refunds, tickets, and graph context.",
            "operator_checklist": checklist,
            "evidence": {
                "risk_signals": state["risk_signals"],
                "top_runbook": state["runbook_matches"][0]["id"] if state.get("runbook_matches") else None,
                "graph_hints": state.get("graph_hints", [])[:3],
            },
        }


class LLMRecommendationWriter:
    """LLM-backed recommendation writer constrained to prepared evidence."""

    def __init__(self, model):
        self.model = model
        self._count = 0

    def write(self, state: dict[str, Any]) -> dict[str, Any]:
        self._count += 1
        customer_id = state["customer_id"]
        risk_level = state["risk_signals"]["risk_level"]
        next_action = "manual_review_before_refund" if risk_level == "high" else "standard_refund_review"
        prompt = self._prompt(state, next_action)
        response = self.model.invoke(prompt)
        summary = getattr(response, "content", str(response))
        return {
            "id": f"rec_{customer_id.lower()}_{self._count}",
            "intent": state.get("intent", "commerce_ops_question"),
            "next_action": next_action,
            "summary": summary,
            "operator_checklist": [
                "Review the evidence packet before taking action.",
                "Confirm order, refund, ticket, and graph context match the customer request.",
                "Escalate to a human operator when risk is high or evidence conflicts.",
            ],
            "evidence": {
                "risk_signals": state["risk_signals"],
                "top_runbook": state["runbook_matches"][0]["id"] if state.get("runbook_matches") else None,
                "graph_hints": state.get("graph_hints", [])[:3],
            },
        }

    def _prompt(self, state: dict[str, Any], next_action: str) -> str:
        return f"""
You are a commerce operations assistant.

Use only the evidence below. Do not invent facts, policies, order IDs, product IDs, customer details, or database records.
Return a concise operator-facing recommendation explaining why the next action is `{next_action}`.

Customer:
{state.get("customer_summary")}

Orders:
{state.get("orders")}

Refunds:
{state.get("refunds")}

Support tickets:
{state.get("support_tickets")}

Graph hints:
{state.get("graph_hints")}

Runbook matches:
{state.get("runbook_matches")}

Risk signals:
{state.get("risk_signals")}
""".strip()
