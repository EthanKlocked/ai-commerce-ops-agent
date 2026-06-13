# Creator Handoff — AI Commerce Ops Agent 1-Day MVP

## Purpose

Build a small interview-prep prototype that demonstrates, in working code, how an AI-native commerce operations backend can combine:

- Central Data Layer
- MCP tool boundary
- LangGraph-style agent workflow
- Neo4j/graph ontology concepts
- SSE operational event stream
- lightweight runbook/document retrieval

The goal is not production completeness. The goal is an explainable demo for AIRS Medical AX Engineer and Enhans Backend Engineer interviews.

## 1-Day MVP Scope

### Must Build

1. FastAPI backend with three demo endpoints:
   - `POST /agent/analyze-customer`
   - `GET /events`
   - `POST /events/refund-request`
2. Central Data Layer abstraction that gathers information from:
   - structured commerce repository
   - graph relationship repository
   - runbook search repository
3. Sample commerce data for customers, orders, products, refunds, and tickets.
4. Graph ontology projection for Customer, Order, Product, Category, SupportTicket, and IssueType relationships.
5. LangGraph-style workflow with explicit nodes:
   - classify intent
   - load structured profile
   - load graph context
   - search runbooks
   - calculate risk signals
   - synthesize recommendation
   - log agent usage
6. MCP server exposing agent-safe tools:
   - `get_customer_profile`
   - `search_orders`
   - `get_refund_history`
   - `query_related_graph`
   - `search_runbook`
   - `create_operator_recommendation`
7. SSE event stream where a refund request creates an event and recommendation.
8. README with local setup, architecture, demo commands, and interview talking points.
9. Tests for core workflow and API behavior.

### Intentionally Simplified

- Use local JSON-backed sample data for deterministic tests and fast demo startup.
- Provide Docker Compose and SQL/Cypher seed artifacts to explain PostgreSQL/Neo4j mapping, but keep the required test suite independent from external DB services.
- Implement a LangGraph-compatible fallback workflow if `langgraph` is unavailable, while documenting the mapping to LangGraph nodes.
- Implement MCP server in a way that runs when the MCP Python SDK is installed; keep API and tests usable without launching an MCP client.

### Nice-to-Have After MVP

- Real PostgreSQL adapter with SQLAlchemy.
- Real Neo4j adapter using `neo4j` driver.
- DuckDB OLAP endpoint for refund/product trend analysis.
- Operator frontend.
- Feedback accept/reject loop.

## Demo Scenarios

1. Refund risk analysis for customer `C-1003`.
2. Product issue pattern around product `P-2002`.
3. Real-time refund event through `POST /events/refund-request` and `GET /events`.

## Acceptance Criteria

- `pytest` passes locally.
- FastAPI app starts locally.
- `POST /agent/analyze-customer` returns a response that includes customer summary, orders, refund history, graph hints, relevant runbook, risk signals, and operator action.
- `POST /events/refund-request` creates a recommendation and makes it visible on the SSE stream.
- README explains why MCP, LangGraph, Neo4j, SSE, and Central Data Layer are used and how to discuss them in interviews.
