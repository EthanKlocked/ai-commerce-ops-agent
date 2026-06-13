
from __future__ import annotations

from commerce_ops_agent.agent.workflow import build_demo_workflow
from commerce_ops_agent.data.central_layer import build_demo_central_layer
from commerce_ops_agent.data.graph_repository import build_demo_graph_repository
from commerce_ops_agent.data.runbook_repository import build_demo_runbook_repository


def get_customer_profile(customer_id: str):
    return build_demo_central_layer().commerce.get_customer_profile(customer_id)


def search_orders(customer_id: str):
    return build_demo_central_layer().commerce.search_orders(customer_id)


def get_refund_history(customer_id: str):
    return build_demo_central_layer().commerce.get_refund_history(customer_id)


def query_related_graph(customer_id: str | None = None, product_id: str | None = None):
    graph = build_demo_graph_repository()
    if product_id:
        return graph.query_product_issue_pattern(product_id)
    if customer_id:
        return graph.query_customer_relationships(customer_id)
    raise ValueError("customer_id or product_id is required")


def search_runbook(query: str):
    return build_demo_runbook_repository().search(query)


def create_operator_recommendation(customer_id: str, query: str):
    return build_demo_workflow().analyze_customer(customer_id=customer_id, query=query)["recommendation"]
