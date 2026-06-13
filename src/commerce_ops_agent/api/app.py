
from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

from commerce_ops_agent.agent.workflow import build_demo_workflow
from commerce_ops_agent.events.bus import EventBus

from .schemas import AnalyzeCustomerRequest, RefundRequestEvent


def create_app() -> FastAPI:
    app = FastAPI(title="AI Commerce Ops Agent", version="0.1.0")
    workflow = build_demo_workflow()
    bus = EventBus()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/agent/analyze-customer")
    def analyze_customer(payload: AnalyzeCustomerRequest):
        return workflow.analyze_customer(customer_id=payload.customer_id, query=payload.query)

    @app.post("/events/refund-request")
    def refund_request(payload: RefundRequestEvent):
        query = f"Customer {payload.customer_id} requested another refund for order {payload.order_id}: {payload.reason}"
        result = workflow.analyze_customer(customer_id=payload.customer_id, query=query)
        event = bus.publish(
            "refund_request",
            {
                "customer_id": payload.customer_id,
                "order_id": payload.order_id,
                "reason": payload.reason,
                "recommendation_id": result["recommendation"]["id"],
                "next_action": result["recommendation"]["next_action"],
            },
        )
        return {
            "event_id": event["id"],
            "operator_checklist": result["recommendation"]["operator_checklist"],
            "recommendation": result["recommendation"],
        }

    @app.get("/events", response_class=PlainTextResponse)
    def events():
        return bus.render_all_as_sse()

    return app


app = create_app()
