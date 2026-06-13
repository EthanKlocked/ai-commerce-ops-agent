# AI Commerce Ops Agent Implementation Plan

**Goal:** Build a 1-day MVP backend demo that shows how an AI commerce operations agent can combine central data access, graph context, MCP tools, workflow orchestration, and SSE events.

**Architecture:** The app uses FastAPI as the demo surface. A Central Data Layer coordinates structured commerce data, graph context, and runbook search. A workflow module executes explicit LangGraph-style nodes, then logs the recommendation and emits events.

**Tech Stack:** Python, FastAPI, pytest, optional MCP Python SDK, optional LangGraph, Docker Compose artifacts for PostgreSQL/Neo4j.

---

## 1-Day MVP Build Order

### Task 1: Repository and docs scaffold

**Objective:** Preserve the original brief and create execution docs.

**Files:**
- `docs/PROJECT_BRIEF.md`
- `docs/CREATOR_HANDOFF.md`
- `docs/IMPLEMENTATION_PLAN.md`
- `docs/DECISIONS.md`
- `docs/QA_REPORT.md`

**Why this tech/workflow matters:** Interview prototypes are easier to explain when the scope boundary is explicit. This prevents overbuilding while preserving a clear story about tradeoffs.

**Interview explanation:** “I started by turning a broad prototype brief into a bounded MVP, then separated demo-critical concepts from production extensions.”

### Task 2: Data model and fixtures

**Objective:** Create deterministic sample commerce data.

**Files:**
- `src/commerce_ops_agent/data/sample_data.py`
- `src/commerce_ops_agent/domain/models.py`
- `tests/test_central_data_layer.py`

**TDD Steps:**
1. Test that customer `C-1003` has repeated refund history and unresolved tickets.
2. Implement Pydantic/domain models and fixture repository.
3. Run `uv run pytest tests/test_central_data_layer.py -q`.

**Why:** The central data layer needs stable representative data so the demo is deterministic.

**Interview explanation:** “The prototype keeps canonical commerce entities in structured data first, then projects relationships and agent tools from that source.”

### Task 3: Central Data Layer

**Objective:** Provide one service for agent-safe data retrieval.

**Files:**
- `src/commerce_ops_agent/data/central_layer.py`
- `tests/test_central_data_layer.py`

**TDD Steps:**
1. Test `build_customer_context("C-1003")` returns structured profile, orders, refunds, tickets, graph hints, and runbook matches.
2. Implement repositories and service.
3. Run central layer tests.

**Why:** A Central Data Layer prevents the LLM/agent from directly coupling to every database.

**Interview explanation:** “The agent asks for task-specific context through a controlled layer instead of reading databases directly.”

### Task 4: Graph ontology projection

**Objective:** Implement relationship queries and document Neo4j mapping.

**Files:**
- `src/commerce_ops_agent/data/graph_repository.py`
- `infra/neo4j/seed.cypher`
- `docs/DECISIONS.md`
- `tests/test_graph_repository.py`

**TDD Steps:**
1. Test that product `P-2002` links to issue types and affected customers.
2. Implement in-memory graph repository with relationship objects.
3. Add Cypher seed file showing equivalent Neo4j projection.

**Why:** Graph DBs make indirect relationship questions explainable.

**Interview explanation:** “Neo4j is useful when the question is not just ‘what rows match’ but ‘how are customers, products, tickets, and issue types connected?’”

### Task 5: Runbook search

**Objective:** Add local runbook retrieval for support policies.

**Files:**
- `src/commerce_ops_agent/data/runbook_repository.py`
- `runbooks/*.md`
- `tests/test_runbook_repository.py`

**TDD Steps:**
1. Test refund queries retrieve refund escalation policy.
2. Implement simple keyword scoring.
3. Run runbook tests.

**Why:** Vector/document search represents the unstructured knowledge side of the central data layer.

**Interview explanation:** “Structured DB, graph DB, and vector/document search answer different parts of the same operator question.”

### Task 6: LangGraph-style workflow

**Objective:** Implement explicit agent workflow nodes.

**Files:**
- `src/commerce_ops_agent/agent/workflow.py`
- `tests/test_agent_workflow.py`

**TDD Steps:**
1. Test customer analysis response includes risk level, evidence, tools used, and recommendation.
2. Implement node-by-node workflow.
3. Run workflow tests.

**Why:** The workflow demonstrates controlled agent orchestration instead of a one-shot chatbot.

**Interview explanation:** “Each node has a specific responsibility, making tool use observable and debuggable.”

### Task 7: FastAPI and SSE endpoints

**Objective:** Expose demo APIs and event stream.

**Files:**
- `src/commerce_ops_agent/api/app.py`
- `src/commerce_ops_agent/api/schemas.py`
- `src/commerce_ops_agent/events/bus.py`
- `tests/test_api.py`

**TDD Steps:**
1. Test `POST /agent/analyze-customer` for `C-1003`.
2. Test `POST /events/refund-request` returns recommendation and event id.
3. Test event formatting function produces SSE-compatible messages.
4. Implement endpoints.

**Why:** SSE is the simplest real-time event demo for backend interviews.

**Interview explanation:** “I used SSE because the server only needs to push operational events to the browser/operator; WebSocket would be heavier unless bidirectional messaging is required.”

### Task 8: MCP server

**Objective:** Expose safe tools for agent clients.

**Files:**
- `src/commerce_ops_agent/mcp_server.py`
- `tests/test_mcp_tools.py`

**TDD Steps:**
1. Test tool functions can be called directly.
2. Implement MCP server registration behind optional SDK import.
3. Document run command.

**Why:** MCP defines a controlled boundary between the agent and backend operations.

**Interview explanation:** “MCP tools expose explicit capabilities like customer lookup and graph search; the model never receives raw database credentials.”

### Task 9: README, QA, commit

**Objective:** Make the prototype runnable and explainable.

**Files:**
- `README.md`
- `docs/QA_REPORT.md`

**Verification:**
- `uv sync --extra dev`
- `uv run pytest -q`
- `uv run uvicorn commerce_ops_agent.api.app:create_app --factory --reload`

**Interview explanation:** The README doubles as a rehearsal script for both target roles.
