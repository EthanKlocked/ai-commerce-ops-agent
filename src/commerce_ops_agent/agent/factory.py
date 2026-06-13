from __future__ import annotations

from typing import Any

from commerce_ops_agent.agent.config import AgentRuntimeConfig
from commerce_ops_agent.agent.langgraph_workflow import build_commerce_ops_graph
from commerce_ops_agent.agent.llm import build_chat_model
from commerce_ops_agent.agent.recommendation_writer import LLMRecommendationWriter, RuleBasedRecommendationWriter
from commerce_ops_agent.data.central_layer import CentralDataLayer, build_demo_central_layer


class CommerceOpsWorkflow:
    """Compatibility wrapper around the LangGraph workflow.

    Existing FastAPI and MCP paths call `analyze_customer`; internally this now
    invokes a compiled LangGraph StateGraph rather than a hand-written sequence.
    """

    def __init__(self, graph):
        self.graph = graph
        self.usage_logs: list[dict[str, Any]] = []

    def analyze_customer(self, customer_id: str, query: str) -> dict[str, Any]:
        result = self.graph.invoke({"customer_id": customer_id, "query": query, "workflow_trace": []})
        self.log_agent_usage(customer_id, query, result)
        return result

    def log_agent_usage(self, customer_id: str, query: str, result: dict[str, Any]) -> None:
        self.usage_logs.append(
            {
                "customer_id": customer_id,
                "query": query,
                "workflow_nodes": result["workflow_trace"],
                "tools_used": result["tools_used"],
                "recommendation_id": result["recommendation"]["id"],
                "answer": result["recommendation"]["summary"],
                "feedback": None,
            }
        )


def build_agent_graph(
    config: AgentRuntimeConfig | None = None,
    central_layer: CentralDataLayer | None = None,
):
    config = config or AgentRuntimeConfig.from_env()
    central_layer = central_layer or build_demo_central_layer()
    if config.enable_llm_recommendation:
        writer = LLMRecommendationWriter(build_chat_model(config))
    else:
        writer = RuleBasedRecommendationWriter()
    return build_commerce_ops_graph(central_layer=central_layer, recommendation_writer=writer)


def build_demo_workflow(config: AgentRuntimeConfig | None = None) -> CommerceOpsWorkflow:
    return CommerceOpsWorkflow(build_agent_graph(config=config or AgentRuntimeConfig.from_env()))
