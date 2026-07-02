
from __future__ import annotations

from typing import Any

from commerce_ops_agent.domain.models import CustomerContext
from commerce_ops_agent.data.errors import CustomerNotFoundError

from .graph_repository import GraphRepository, build_demo_graph_repository
from .runbook_repository import RunbookRepository, build_demo_runbook_repository
from .sample_data import CUSTOMERS, ORDER_ITEMS, ORDERS, PRODUCTS, REFUNDS, SUPPORT_TICKETS


class CommerceRepository:
    def __init__(self, customers, orders, order_items, products, refunds, tickets):
        self.customers = customers
        self.orders = orders
        self.order_items = order_items
        self.products = products
        self.refunds = refunds
        self.tickets = tickets

    def customer_exists(self, customer_id: str) -> bool:
        return any(customer["id"] == customer_id for customer in self.customers)

    def get_customer_profile(self, customer_id: str) -> dict[str, Any]:
        for customer in self.customers:
            if customer["id"] == customer_id:
                return dict(customer)
        raise CustomerNotFoundError(customer_id)

    def search_orders(self, customer_id: str) -> list[dict[str, Any]]:
        orders = [dict(order) for order in self.orders if order["customer_id"] == customer_id]
        for order in orders:
            items = [dict(item) for item in self.order_items if item["order_id"] == order["id"]]
            for item in items:
                item["product"] = next(product for product in self.products if product["id"] == item["product_id"])
            order["items"] = items
        return orders

    def get_refund_history(self, customer_id: str) -> list[dict[str, Any]]:
        order_ids = {order["id"] for order in self.search_orders(customer_id)}
        return [dict(refund) for refund in self.refunds if refund["order_id"] in order_ids]

    def get_support_tickets(self, customer_id: str) -> list[dict[str, Any]]:
        return [dict(ticket) for ticket in self.tickets if ticket["customer_id"] == customer_id]


class CentralDataLayer:
    def __init__(self, commerce: CommerceRepository, graph: GraphRepository, runbooks: RunbookRepository):
        self.commerce = commerce
        self.graph = graph
        self.runbooks = runbooks

    def build_customer_context(self, customer_id: str, query: str) -> CustomerContext:
        tools_used = ["get_customer_profile", "search_orders", "get_refund_history", "query_related_graph", "search_runbook"]
        customer = self.commerce.get_customer_profile(customer_id)
        orders = self.commerce.search_orders(customer_id)
        refunds = self.commerce.get_refund_history(customer_id)
        tickets = self.commerce.get_support_tickets(customer_id)
        graph_context = self.graph.query_customer_relationships(customer_id)
        graph_hints = self._graph_hints(graph_context)
        runbook_matches = self.runbooks.search(query)
        risk_signals = self._score_risk(customer, orders, refunds, tickets, graph_context)
        return CustomerContext(customer, orders, refunds, tickets, graph_hints, runbook_matches, risk_signals, tools_used)

    def _graph_hints(self, graph_context: dict[str, Any]) -> list[str]:
        hints = []
        for product_id in graph_context["product_ids"]:
            hints.append(f"Product {product_id} appears in this customer's order/ticket graph")
        for issue_type in graph_context["issue_types"]:
            hints.append(f"Repeated issue type detected through graph: {issue_type}")
        hints.extend(graph_context["relationship_paths"][:3])
        return hints

    def _score_risk(self, customer, orders, refunds, tickets, graph_context):
        refund_count = len(refunds)
        unresolved_ticket_count = sum(1 for t in tickets if t["status"] != "closed")
        high_value_order_count = sum(1 for o in orders if o["total_amount"] >= 300)
        repeated_issue_type = any(graph_context["issue_types"].count(issue) > 1 for issue in graph_context["issue_types"])
        risk_points = refund_count + unresolved_ticket_count + high_value_order_count + (1 if customer["segment"] == "VIP" else 0)
        return {
            "refund_count": refund_count,
            "unresolved_ticket_count": unresolved_ticket_count,
            "high_value_order_count": high_value_order_count,
            "repeated_issue_type": repeated_issue_type or "damaged_item" in graph_context["issue_types"],
            "risk_level": "high" if risk_points >= 4 else "medium" if risk_points >= 2 else "low",
        }


def build_demo_commerce_repository() -> CommerceRepository:
    return CommerceRepository(CUSTOMERS, ORDERS, ORDER_ITEMS, PRODUCTS, REFUNDS, SUPPORT_TICKETS)


def build_demo_central_layer() -> CentralDataLayer:
    return CentralDataLayer(build_demo_commerce_repository(), build_demo_graph_repository(), build_demo_runbook_repository())
