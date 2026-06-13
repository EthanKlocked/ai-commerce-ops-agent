
CUSTOMERS = [
    {"id": "C-1001", "name": "Mina Park", "segment": "standard", "created_at": "2025-11-02", "lifetime_value": 420.0},
    {"id": "C-1003", "name": "Hyun Kim", "segment": "VIP", "created_at": "2024-04-18", "lifetime_value": 3450.0},
]

PRODUCTS = [
    {"id": "P-2001", "name": "Smart humidifier", "category": "home", "price": 89.0},
    {"id": "P-2002", "name": "Premium air purifier", "category": "appliance", "price": 399.0},
]

ORDERS = [
    {"id": "O-9001", "customer_id": "C-1003", "status": "delivered", "total_amount": 399.0, "ordered_at": "2026-05-02"},
    {"id": "O-9002", "customer_id": "C-1003", "status": "refunded", "total_amount": 798.0, "ordered_at": "2026-05-20"},
    {"id": "O-9003", "customer_id": "C-1003", "status": "refund_requested", "total_amount": 399.0, "ordered_at": "2026-06-10"},
    {"id": "O-9004", "customer_id": "C-1001", "status": "delivered", "total_amount": 89.0, "ordered_at": "2026-06-01"},
]

ORDER_ITEMS = [
    {"id": "OI-1", "order_id": "O-9001", "product_id": "P-2002", "quantity": 1, "unit_price": 399.0},
    {"id": "OI-2", "order_id": "O-9002", "product_id": "P-2002", "quantity": 2, "unit_price": 399.0},
    {"id": "OI-3", "order_id": "O-9003", "product_id": "P-2002", "quantity": 1, "unit_price": 399.0},
    {"id": "OI-4", "order_id": "O-9004", "product_id": "P-2001", "quantity": 1, "unit_price": 89.0},
]

PAYMENTS = [
    {"id": "PAY-1", "order_id": "O-9001", "method": "card", "amount": 399.0, "status": "captured", "paid_at": "2026-05-02"},
    {"id": "PAY-2", "order_id": "O-9002", "method": "card", "amount": 798.0, "status": "refunded", "paid_at": "2026-05-20"},
    {"id": "PAY-3", "order_id": "O-9003", "method": "card", "amount": 399.0, "status": "captured", "paid_at": "2026-06-10"},
]

REFUNDS = [
    {"id": "R-7001", "order_id": "O-9002", "amount": 399.0, "reason": "damaged item", "status": "approved", "requested_at": "2026-05-22"},
    {"id": "R-7002", "order_id": "O-9002", "amount": 399.0, "reason": "missing accessory", "status": "approved", "requested_at": "2026-05-24"},
    {"id": "R-7003", "order_id": "O-9003", "amount": 399.0, "reason": "damaged item", "status": "requested", "requested_at": "2026-06-12"},
]

SUPPORT_TICKETS = [
    {"id": "T-501", "customer_id": "C-1003", "order_id": "O-9002", "issue_type": "damaged_item", "status": "closed", "content": "Air purifier arrived with cracked case.", "created_at": "2026-05-22"},
    {"id": "T-502", "customer_id": "C-1003", "order_id": "O-9003", "issue_type": "damaged_item", "status": "open", "content": "Second air purifier has similar damage.", "created_at": "2026-06-12"},
    {"id": "T-503", "customer_id": "C-1001", "order_id": "O-9004", "issue_type": "delivery_delay", "status": "closed", "content": "Shipment delayed one day.", "created_at": "2026-06-04"},
]

RUNBOOKS = [
    {
        "id": "refund-escalation",
        "title": "Repeated refund escalation policy",
        "content": "When a VIP or high-value customer requests repeated refunds, the operator should pause automatic refund, review recent orders and support tickets, check for repeated product issue patterns, then offer replacement or manual review before refund approval.",
        "keywords": ["refund", "repeated", "vip", "damaged", "operator", "manual", "review"],
    },
    {
        "id": "product-quality-investigation",
        "title": "Product quality investigation",
        "content": "If several customers report the same product and issue type, cluster related tickets by product, category, and issue type before escalating to product operations.",
        "keywords": ["product", "issue", "cluster", "quality", "damaged", "category"],
    },
]
