from commerce_ops_agent.agent.config import AgentRuntimeConfig
from commerce_ops_agent.agent.factory import build_agent_graph, build_demo_workflow
from commerce_ops_agent.agent.recommendation_writer import LLMRecommendationWriter


class FakeModel:
    def invoke(self, prompt: str):
        self.last_prompt = prompt

        class Response:
            content = "Review refund manually because the customer has repeated damaged-item evidence."

        return Response()


def test_runtime_config_defaults_to_gemini_with_llm_disabled():
    config = AgentRuntimeConfig()

    assert config.model_provider == "gemini"
    assert config.model_name == "gemini-1.5-flash"
    assert config.enable_llm_recommendation is False
    assert config.graph_backend == "memory"


def test_langgraph_agent_preserves_existing_response_shape_with_rule_writer():
    graph = build_agent_graph(AgentRuntimeConfig(enable_llm_recommendation=False))

    result = graph.invoke(
        {
            "customer_id": "C-1003",
            "query": "Customer C-1003 requested another refund. Check risk and suggest next action.",
        }
    )

    assert result["customer_summary"]["id"] == "C-1003"
    assert result["risk_signals"]["risk_level"] == "high"
    assert result["recommendation"]["next_action"] == "manual_review_before_refund"
    assert result["workflow_trace"] == [
        "classify_intent",
        "load_structured_profile",
        "query_graph_context",
        "search_runbooks",
        "score_risk",
        "create_recommendation",
        "log_agent_usage",
    ]


def test_compatibility_workflow_uses_langgraph_and_logs_usage():
    workflow = build_demo_workflow()

    result = workflow.analyze_customer(customer_id="C-1003", query="refund risk")

    assert result["recommendation"]["next_action"] == "manual_review_before_refund"
    assert len(workflow.usage_logs) == 1
    assert workflow.usage_logs[0]["recommendation_id"] == result["recommendation"]["id"]


def test_llm_recommendation_writer_uses_evidence_packet_without_raw_db_access():
    model = FakeModel()
    writer = LLMRecommendationWriter(model=model)

    recommendation = writer.write(
        {
            "customer_id": "C-1003",
            "customer_summary": {"id": "C-1003", "segment": "VIP"},
            "orders": [{"id": "O-9003", "status": "paid"}],
            "refunds": [{"id": "R-7001", "status": "approved"}],
            "support_tickets": [{"id": "T-502", "issue_type": "damaged_item"}],
            "graph_hints": ["Customer(C-1003)-OPENED->SupportTicket(T-502)-HAS_ISSUE->damaged_item"],
            "runbook_matches": [{"id": "refund-escalation", "title": "Refund escalation"}],
            "risk_signals": {"risk_level": "high", "refund_count": 2},
        }
    )

    assert recommendation["next_action"] == "manual_review_before_refund"
    assert "Review refund manually" in recommendation["summary"]
    assert "Use only the evidence" in model.last_prompt
    assert "C-1003" in model.last_prompt
