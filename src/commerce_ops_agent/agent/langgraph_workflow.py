from __future__ import annotations

from langgraph.graph import END, StateGraph

from commerce_ops_agent.agent.recommendation_writer import RecommendationWriter
from commerce_ops_agent.agent.state import CommerceAgentState
from commerce_ops_agent.data.central_layer import CentralDataLayer

TRACE = [
    "classify_intent",
    "load_structured_profile",
    "query_graph_context",
    "search_runbooks",
    "score_risk",
    "create_recommendation",
    "log_agent_usage",
]


def _append_trace(state: CommerceAgentState, node: str) -> list[str]:
    return [*state.get("workflow_trace", []), node]


def build_commerce_ops_graph(central_layer: CentralDataLayer, recommendation_writer: RecommendationWriter):
    """Build the code-defined LangGraph workflow for commerce operations analysis."""

    graph = StateGraph(CommerceAgentState)

    def classify_intent(state: CommerceAgentState):
        query = state["query"].lower()
        if "refund" in query:
            intent = "refund_risk_analysis"
        elif "product" in query or "issue" in query:
            intent = "product_issue_pattern"
        else:
            intent = "commerce_ops_question"
        return {"intent": intent, "workflow_trace": _append_trace(state, "classify_intent")}

    def load_structured_profile(state: CommerceAgentState):
        context = central_layer.build_customer_context(customer_id=state["customer_id"], query=state["query"])
        return {
            "customer_summary": context.customer,
            "orders": context.orders,
            "refunds": context.refunds,
            "support_tickets": context.support_tickets,
            "graph_hints": context.graph_hints,
            "runbook_matches": context.runbook_matches,
            "risk_signals": context.risk_signals,
            "tools_used": context.tools_used,
            "workflow_trace": _append_trace(state, "load_structured_profile"),
        }

    def query_graph_context(state: CommerceAgentState):
        return {"workflow_trace": _append_trace(state, "query_graph_context")}

    def search_runbooks(state: CommerceAgentState):
        return {"workflow_trace": _append_trace(state, "search_runbooks")}

    def score_risk(state: CommerceAgentState):
        return {"workflow_trace": _append_trace(state, "score_risk")}

    def create_recommendation(state: CommerceAgentState):
        recommendation = recommendation_writer.write(dict(state))
        tools_used = [*state.get("tools_used", []), "create_operator_recommendation"]
        return {
            "recommendation": recommendation,
            "tools_used": tools_used,
            "workflow_trace": _append_trace(state, "create_recommendation"),
        }

    def log_agent_usage(state: CommerceAgentState):
        return {"workflow_trace": _append_trace(state, "log_agent_usage")}

    graph.add_node("classify_intent", classify_intent)
    graph.add_node("load_structured_profile", load_structured_profile)
    graph.add_node("query_graph_context", query_graph_context)
    graph.add_node("search_runbooks", search_runbooks)
    graph.add_node("score_risk", score_risk)
    graph.add_node("create_recommendation", create_recommendation)
    graph.add_node("log_agent_usage", log_agent_usage)

    graph.set_entry_point("classify_intent")
    graph.add_edge("classify_intent", "load_structured_profile")
    graph.add_edge("load_structured_profile", "query_graph_context")
    graph.add_edge("query_graph_context", "search_runbooks")
    graph.add_edge("search_runbooks", "score_risk")
    graph.add_edge("score_risk", "create_recommendation")
    graph.add_edge("create_recommendation", "log_agent_usage")
    graph.add_edge("log_agent_usage", END)

    return graph.compile()
