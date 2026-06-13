from commerce_ops_agent.data.runbook_repository import build_demo_runbook_repository


def test_refund_query_retrieves_refund_escalation_policy_first():
    repo = build_demo_runbook_repository()

    matches = repo.search("VIP customer asked for another refund after damaged item")

    assert matches[0]["id"] == "refund-escalation"
    assert matches[0]["score"] > 0
    assert "operator" in matches[0]["content"].lower()
