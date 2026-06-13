# AI Commerce Ops Agent

A 1-day interview-prep backend prototype for explaining how an AI-native commerce operations workspace can combine a Central Data Layer, MCP tool boundaries, LangGraph-style workflow orchestration, Neo4j graph relationships, runbook search, and SSE events.

This is intentionally not a polished product. It is a compact, runnable demo for discussing AIRS Medical AX Engineer and Enhans Backend Engineer topics.

## What the demo does

Example operator request:

> Customer C-1003 requested another refund. Check risk and suggest next action.

The backend returns:

- customer summary
- recent orders
- refund history
- support tickets
- graph relationship hints
- relevant runbook policy
- risk signals
- workflow trace
- tool trace
- recommended operator action/checklist

## Architecture

```text
FastAPI API
  ├─ POST /agent/analyze-customer
  ├─ POST /events/refund-request
  └─ GET /events  # SSE stream

CommerceOpsWorkflow  # LangGraph-style explicit nodes
  ├─ classify_intent
  ├─ load_structured_profile
  ├─ query_graph_context
  ├─ search_runbooks
  ├─ score_risk
  ├─ create_recommendation
  └─ log_agent_usage

CentralDataLayer
  ├─ CommerceRepository       # structured commerce data / PostgreSQL-shaped
  ├─ GraphRepository          # Neo4j-shaped relationship projection
  └─ RunbookRepository        # local document retrieval / vector-search-shaped

MCP tools
  ├─ get_customer_profile
  ├─ search_orders
  ├─ get_refund_history
  ├─ query_related_graph
  ├─ search_runbook
  └─ create_operator_recommendation
```

## Why these technologies are used

### Central Data Layer

The agent does not directly query every database. It asks the Central Data Layer for task-specific context. This makes data access observable, testable, and safer.

**Interview line:** “The Central Data Layer is the contract between AI workflows and company data. It composes structured data, graph context, and documents into a controlled evidence packet.”

### MCP

MCP exposes narrow tools such as customer lookup, refund history, graph search, and runbook search. The agent gets capabilities, not raw credentials.

**Interview line:** “MCP is not just a REST endpoint. It is a tool boundary for agent clients, so I can control what operations the model can invoke.”

### LangGraph-style workflow

The workflow is explicit and node-based rather than a one-shot chatbot. Each node maps to a step in the decision process and appears in `workflow_trace`.

**Interview line:** “I separated intent classification, evidence gathering, graph lookup, runbook retrieval, scoring, recommendation, and logging so the workflow is debuggable.”

### Neo4j / graph ontology

The graph layer models relationships like Customer → Order → Product and SupportTicket → IssueType. This helps explain indirect patterns such as repeated product damage across tickets.

**Interview line:** “SQL tells me which rows match. Graph queries help explain how a customer, product, order, ticket, and issue type are connected.”

### SSE

SSE is used for server-to-operator operational events. It is simpler than WebSocket when the server only needs to push updates.

**Interview line:** “For refund-request events, SSE is enough because the operator UI only needs a live feed; WebSocket would be justified later for bidirectional collaboration.”

## Local setup

```bash
uv sync --extra dev
uv run pytest -q
uv run uvicorn commerce_ops_agent.api.app:create_app --factory --reload
```

Then open:

```bash
curl -s http://127.0.0.1:8000/health
```

## Demo commands

Analyze a customer:

```bash
curl -s -X POST http://127.0.0.1:8000/agent/analyze-customer \
  -H 'content-type: application/json' \
  -d '{"customer_id":"C-1003","query":"Customer C-1003 requested another refund. Check risk and suggest next action."}'
```

Create a refund-request event:

```bash
curl -s -X POST http://127.0.0.1:8000/events/refund-request \
  -H 'content-type: application/json' \
  -d '{"customer_id":"C-1003","order_id":"O-9003","reason":"damaged item"}'
```

Read the SSE event feed:

```bash
curl -N http://127.0.0.1:8000/events
```

## Optional MCP server

Core MCP tool functions are directly testable in `src/commerce_ops_agent/mcp_tools.py`. To run the optional SDK-backed MCP server:

```bash
uv sync --extra mcp
uv run python -m commerce_ops_agent.mcp_server
```

## Optional PostgreSQL / Neo4j artifacts

The MVP test suite does not require external DBs, but schema artifacts are included for interview explanation:

- `infra/postgres/schema.sql`
- `infra/neo4j/seed.cypher`
- `docker-compose.yml`

Start services for exploration:

```bash
docker compose up -d
```

The app currently uses deterministic local repositories. Production adapters would plug in behind the same repository interfaces.

## AIRS Medical AX Engineer talking points

- **Central Data Layer:** The agent receives curated context rather than direct DB access.
- **MCP:** Internal tools are exposed through explicit, auditable capabilities.
- **AI Native Workspace:** The demo is not only chat; it combines event flow, tools, evidence, recommendation, and logs.
- **AI Flywheel:** `log_agent_usage` records query, tools, workflow nodes, recommendation, and feedback placeholder for later evaluation data.

## Enhans Backend Engineer talking points

- **Commerce OS backend:** Domain entities include customers, orders, payments, refunds, products, and support tickets.
- **Graph DB / ontology:** Relationship paths explain product/issue patterns that are awkward to express as isolated row lookups.
- **Agentic workflow:** The backend coordinates multiple evidence sources before producing a recommendation.
- **Realtime events:** Refund requests can trigger an agent-generated operator checklist and appear in an SSE feed.

## Current MVP limitations

- Data is deterministic local fixture data, not persistent PostgreSQL rows.
- Neo4j is represented by an in-memory graph repository plus Cypher seed artifact.
- Runbook search uses keyword scoring, not embeddings.
- Workflow is LangGraph-style Python code; wrapping in actual LangGraph is a next step.
- MCP SDK is optional; tool functions are implemented and tested without requiring a live MCP client.
