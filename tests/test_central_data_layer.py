from commerce_ops_agent.data.central_layer import build_demo_central_layer


def test_customer_context_combines_structured_graph_and_runbook_data():
    layer = build_demo_central_layer()

    context = layer.build_customer_context("C-1003", query="another refund for broken item")

    assert context.customer["id"] == "C-1003"
    assert context.customer["segment"] == "VIP"
    assert len(context.refunds) >= 2
    assert any(ticket["status"] == "open" for ticket in context.support_tickets)
    assert any("P-2002" in hint for hint in context.graph_hints)
    assert context.runbook_matches[0]["id"] == "refund-escalation"
    assert "get_customer_profile" in context.tools_used
    assert "query_related_graph" in context.tools_used


def test_risk_signals_flag_repeated_refunds_and_open_tickets():
    layer = build_demo_central_layer()

    context = layer.build_customer_context("C-1003", query="refund risk")

    assert context.risk_signals["refund_count"] >= 2
    assert context.risk_signals["unresolved_ticket_count"] >= 1
    assert context.risk_signals["risk_level"] == "high"


def test_unknown_customer_profile_raises_domain_error():
    from commerce_ops_agent.data.central_layer import build_demo_commerce_repository
    from commerce_ops_agent.data.errors import CustomerNotFoundError

    repo = build_demo_commerce_repository()

    try:
        repo.get_customer_profile("C-DOES-NOT-EXIST")
    except CustomerNotFoundError as exc:
        assert exc.customer_id == "C-DOES-NOT-EXIST"
    else:
        raise AssertionError("Expected CustomerNotFoundError")
