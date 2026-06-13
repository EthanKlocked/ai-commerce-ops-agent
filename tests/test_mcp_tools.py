from commerce_ops_agent.mcp_tools import (
    create_operator_recommendation,
    get_customer_profile,
    get_refund_history,
    query_related_graph,
    search_orders,
    search_runbook,
)


def test_mcp_tool_functions_are_directly_callable():
    profile = get_customer_profile("C-1003")
    orders = search_orders(customer_id="C-1003")
    refunds = get_refund_history("C-1003")
    graph = query_related_graph(customer_id="C-1003")
    runbooks = search_runbook("refund damaged VIP")
    recommendation = create_operator_recommendation(customer_id="C-1003", query="refund risk")

    assert profile["id"] == "C-1003"
    assert orders
    assert len(refunds) >= 2
    assert graph["relationship_paths"]
    assert runbooks[0]["id"] == "refund-escalation"
    assert recommendation["next_action"] == "manual_review_before_refund"
