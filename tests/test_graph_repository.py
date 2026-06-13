from commerce_ops_agent.data.graph_repository import build_demo_graph_repository


def test_product_issue_pattern_links_product_to_customers_and_issue_types():
    graph = build_demo_graph_repository()

    result = graph.query_product_issue_pattern("P-2002")

    assert result["product_id"] == "P-2002"
    assert "damaged_item" in result["issue_types"]
    assert "C-1003" in result["affected_customers"]
    assert any("SupportTicket" in path for path in result["relationship_paths"])
