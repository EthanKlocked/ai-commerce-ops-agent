from commerce_ops_agent.agent.workflow import build_demo_workflow


EXPECTED_TRACE = [
    "classify_intent",
    "load_structured_profile",
    "query_graph_context",
    "search_runbooks",
    "score_risk",
    "create_recommendation",
    "log_agent_usage",
]


def test_workflow_creates_explainable_customer_recommendation():
    workflow = build_demo_workflow()

    result = workflow.analyze_customer(
        customer_id="C-1003",
        query="Customer C-1003 requested another refund. Check risk and suggest next action.",
    )

    assert result["customer_summary"]["id"] == "C-1003"
    assert result["risk_signals"]["risk_level"] == "high"
    assert result["workflow_trace"] == EXPECTED_TRACE
    assert "query_related_graph" in result["tools_used"]
    assert result["recommendation"]["next_action"] == "manual_review_before_refund"
    assert result["recommendation"]["operator_checklist"]


def test_workflow_logs_agent_usage_for_flywheel_story():
    workflow = build_demo_workflow()

    result = workflow.analyze_customer(customer_id="C-1003", query="refund risk")

    logs = workflow.usage_logs
    assert len(logs) == 1
    assert logs[0]["customer_id"] == "C-1003"
    assert logs[0]["recommendation_id"] == result["recommendation"]["id"]
    assert logs[0]["workflow_nodes"] == EXPECTED_TRACE
