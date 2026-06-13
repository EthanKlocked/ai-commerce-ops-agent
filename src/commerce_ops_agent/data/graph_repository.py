
from __future__ import annotations

from typing import Any

from .sample_data import CUSTOMERS, ORDER_ITEMS, ORDERS, PRODUCTS, SUPPORT_TICKETS


class GraphRepository:
    """In-memory graph projection mirroring the Neo4j ontology for deterministic tests."""

    def __init__(self, customers, orders, order_items, products, tickets):
        self.customers = customers
        self.orders = orders
        self.order_items = order_items
        self.products = products
        self.tickets = tickets

    def query_customer_relationships(self, customer_id: str) -> dict[str, Any]:
        orders = [o for o in self.orders if o["customer_id"] == customer_id]
        order_ids = {o["id"] for o in orders}
        items = [i for i in self.order_items if i["order_id"] in order_ids]
        product_ids = {i["product_id"] for i in items}
        tickets = [t for t in self.tickets if t["customer_id"] == customer_id]
        issue_types = sorted({t["issue_type"] for t in tickets})
        product_names = [p["name"] for p in self.products if p["id"] in product_ids]
        paths = []
        for ticket in tickets:
            paths.append(f"Customer({customer_id})-OPENED->SupportTicket({ticket['id']})-HAS_ISSUE->{ticket['issue_type']}")
        for item in items:
            paths.append(f"Customer({customer_id})-PLACED->Order({item['order_id']})-CONTAINS->Product({item['product_id']})")
        return {
            "customer_id": customer_id,
            "product_ids": sorted(product_ids),
            "product_names": product_names,
            "issue_types": issue_types,
            "relationship_paths": paths,
        }

    def query_product_issue_pattern(self, product_id: str) -> dict[str, Any]:
        order_ids = {i["order_id"] for i in self.order_items if i["product_id"] == product_id}
        affected_tickets = [t for t in self.tickets if t["order_id"] in order_ids]
        affected_customers = sorted({t["customer_id"] for t in affected_tickets})
        issue_types = sorted({t["issue_type"] for t in affected_tickets})
        paths = [
            f"Product({product_id})<-CONTAINS-Order({ticket['order_id']})<-ABOUT-SupportTicket({ticket['id']})-HAS_ISSUE->{ticket['issue_type']}"
            for ticket in affected_tickets
        ]
        return {
            "product_id": product_id,
            "affected_customers": affected_customers,
            "issue_types": issue_types,
            "relationship_paths": paths,
        }


def build_demo_graph_repository() -> GraphRepository:
    return GraphRepository(CUSTOMERS, ORDERS, ORDER_ITEMS, PRODUCTS, SUPPORT_TICKETS)
