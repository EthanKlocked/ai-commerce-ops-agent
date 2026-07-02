from fastapi.testclient import TestClient

from commerce_ops_agent.api.app import create_app
from commerce_ops_agent.events.bus import format_sse


def test_analyze_customer_endpoint_returns_full_demo_payload():
    client = TestClient(create_app())

    response = client.post(
        "/agent/analyze-customer",
        json={
            "customer_id": "C-1003",
            "query": "Customer C-1003 requested another refund. Check risk and suggest next action.",
        },
    )

    assert response.status_code == 200
    body = response.json()
    for field in [
        "customer_summary",
        "orders",
        "refunds",
        "support_tickets",
        "graph_hints",
        "runbook_matches",
        "risk_signals",
        "tools_used",
        "workflow_trace",
        "recommendation",
    ]:
        assert field in body
    assert body["recommendation"]["next_action"] == "manual_review_before_refund"


def test_refund_event_endpoint_creates_recommendation_and_event_id():
    client = TestClient(create_app())

    response = client.post(
        "/events/refund-request",
        json={"customer_id": "C-1003", "order_id": "O-9003", "reason": "damaged item"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["event_id"].startswith("evt_")
    assert body["operator_checklist"]
    assert body["recommendation"]["next_action"] == "manual_review_before_refund"


def test_sse_format_includes_id_event_retry_and_json_data():
    message = format_sse(event_id="evt_1", event="refund_request", data={"customer_id": "C-1003"}, retry=1500)

    assert "id: evt_1" in message
    assert "event: refund_request" in message
    assert "retry: 1500" in message
    assert 'data: {"customer_id":"C-1003"}' in message
    assert message.endswith("\n\n")



def test_analyze_customer_unknown_customer_returns_404_json():
    client = TestClient(create_app())

    response = client.post(
        "/agent/analyze-customer",
        json={"customer_id": "C-DOES-NOT-EXIST", "query": "refund risk"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Customer not found"}


def test_refund_event_unknown_customer_returns_404_json():
    client = TestClient(create_app())

    response = client.post(
        "/events/refund-request",
        json={"customer_id": "C-DOES-NOT-EXIST", "order_id": "O-404", "reason": "damaged item"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Customer not found"}
