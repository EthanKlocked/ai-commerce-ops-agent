# AI Commerce Ops Agent

A backend prototype for explaining how an AI-native commerce operations workspace can combine a Central Data Layer, MCP tool boundaries, real LangGraph workflow orchestration, optional Gemini-backed recommendation writing, Neo4j-shaped graph relationships, runbook search, and SSE events.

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

CommerceOpsWorkflow  # compatibility wrapper over compiled LangGraph StateGraph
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

### LangGraph workflow

The workflow now runs through a compiled LangGraph `StateGraph`. The graph topology is code-defined for readability and testability, while model/provider switches are injected through environment config.

**Interview line:** “I modelled the commerce operation as explicit LangGraph state transitions. Data retrieval and risk scoring stay deterministic, while the recommendation writer can optionally use Gemini over a prepared evidence packet.”

### Neo4j / graph ontology

The graph layer models relationships like Customer → Order → Product and SupportTicket → IssueType. This helps explain indirect patterns such as repeated product damage across tickets.

**Interview line:** “SQL tells me which rows match. Graph queries help explain how a customer, product, order, ticket, and issue type are connected.”

### SSE

SSE is used for server-to-operator operational events. It is simpler than WebSocket when the server only needs to push updates.

**Interview line:** “For refund-request events, SSE is enough because the operator UI only needs a live feed; WebSocket would be justified later for bidirectional collaboration.”

## Local setup

### Option A — Docker Compose, recommended

This path packages the API server and databases together for a reproducible demo/runtime shape. Prefer Docker Compose v2 (`docker compose`); legacy `docker-compose` can be used as a fallback on older local installs:

```bash
cp .env.example .env
# Optional: edit .env only if you want to override demo DB passwords or add GOOGLE_API_KEY.
docker compose up --build
# If your Docker install still exposes only the legacy plugin binary:
# docker-compose up --build
```

Then open:

```bash
curl -s http://127.0.0.1:8000/health
```

Compose starts:

- `api`: FastAPI app on `http://127.0.0.1:8000`
- `postgres`: PostgreSQL on `localhost:5432`, with `infra/postgres/schema.sql` mounted for initialization
- `neo4j`: Neo4j browser on `http://127.0.0.1:7474`, Bolt on `localhost:7687`

Inside the composed network, the API reaches databases through service names:

```env
POSTGRES_HOST=postgres
NEO4J_URI=bolt://neo4j:7687
```

The current application still defaults to deterministic in-memory repositories for interview-safe demos. The database containers and env contract are included so real PostgreSQL/Neo4j adapters can plug in behind the existing repository interfaces.

### Option B — local Python runtime

```bash
uv sync --extra dev --extra llm
uv run --extra dev --extra llm python -m pytest -q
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

## Optional Gemini recommendation writer

The default local path remains deterministic. To test Gemini-backed recommendation writing, copy `.env.sample` to `.env`, add `GOOGLE_API_KEY`, and enable the LLM writer:

```bash
ENABLE_LLM_RECOMMENDATION=true
MODEL_PROVIDER=gemini
MODEL_NAME=gemini-1.5-flash
```

The LLM node receives only the prepared evidence packet from the LangGraph state; it does not query databases or tools directly.

## Optional MCP server

Core MCP tool functions are directly testable in `src/commerce_ops_agent/mcp_tools.py`. To run the optional SDK-backed MCP server:

```bash
uv sync --extra mcp
uv run python -m commerce_ops_agent.mcp_server
```

## Optional PostgreSQL / Neo4j adapters

The composed runtime includes PostgreSQL and Neo4j containers so the deployment package has stable service boundaries:

- `infra/postgres/schema.sql`
- `infra/neo4j/seed.cypher`
- `docker-compose.yml`
- `.env.example`

No external database account is required for the default local demo. `docker compose up --build` starts local database containers with demo credentials from `.env.example` or compose defaults.

The app currently uses deterministic local repositories. Production adapters would plug in behind the same repository interfaces and should receive real credentials through deployment-managed environment variables or secrets, not committed files.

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
- Gemini recommendation writing is optional; the default path is deterministic for local tests.
- MCP SDK is optional; tool functions are implemented and tested without requiring a live MCP client.
