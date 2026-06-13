
from __future__ import annotations

from typing import Any

from commerce_ops_agent.data.central_layer import CentralDataLayer, build_demo_central_layer

TRACE = [
    "classify_intent",
    "load_structured_profile",
    "query_graph_context",
    "search_runbooks",
    "score_risk",
    "create_recommendation",
    "log_agent_usage",
]


class CommerceOpsWorkflow:
    def __init__(self, central_layer: CentralDataLayer):
        self.central_layer = central_layer
        self.usage_logs: list[dict[str, Any]] = []

    def analyze_customer(self, customer_id: str, query: str) -> dict[str, Any]:
        intent = self.classify_intent(query)
        context = self.load_structured_profile(customer_id, query)
        self.query_graph_context(context)
        self.search_runbooks(context)
        self.score_risk(context)
        recommendation = self.create_recommendation(customer_id, intent, context)
        result = {
            "customer_summary": context.customer,
            "orders": context.orders,
            "refunds": context.refunds,
            "support_tickets": context.support_tickets,
            "graph_hints": context.graph_hints,
            "runbook_matches": context.runbook_matches,
            "risk_signals": context.risk_signals,
            "tools_used": [*context.tools_used, "create_operator_recommendation"],
            "workflow_trace": TRACE.copy(),
            "recommendation": recommendation,
        }
        self.log_agent_usage(customer_id, query, result)
        return result

    def classify_intent(self, query: str) -> str:
        lowered = query.lower()
        if "refund" in lowered:
            return "refund_risk_analysis"
        if "product" in lowered or "issue" in lowered:
            return "product_issue_pattern"
        return "commerce_ops_question"

    def load_structured_profile(self, customer_id: str, query: str):
        return self.central_layer.build_customer_context(customer_id, query)

    def query_graph_context(self, context):
        return context.graph_hints

    def search_runbooks(self, context):
        return context.runbook_matches

    def score_risk(self, context):
        return context.risk_signals

    def create_recommendation(self, customer_id: str, intent: str, context) -> dict[str, Any]:
        risk_level = context.risk_signals["risk_level"]
        recommendation_id = f"rec_{customer_id.lower()}_{len(self.usage_logs)+1}"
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
            "intent": intent,
            "next_action": next_action,
            "summary": f"Customer {customer_id} has {risk_level} refund risk based on refunds, tickets, and graph context.",
            "operator_checklist": checklist,
            "evidence": {
                "risk_signals": context.risk_signals,
                "top_runbook": context.runbook_matches[0]["id"] if context.runbook_matches else None,
                "graph_hints": context.graph_hints[:3],
            },
        }

    def log_agent_usage(self, customer_id: str, query: str, result: dict[str, Any]) -> None:
        self.usage_logs.append(
            {
                "customer_id": customer_id,
                "query": query,
                "workflow_nodes": TRACE.copy(),
                "tools_used": result["tools_used"],
                "recommendation_id": result["recommendation"]["id"],
                "answer": result["recommendation"]["summary"],
                "feedback": None,
            }
        )


def build_demo_workflow() -> CommerceOpsWorkflow:
    return CommerceOpsWorkflow(build_demo_central_layer())
