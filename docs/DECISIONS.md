# Decisions

## D1 — Scope: 1-Day MVP over full product

The source brief contains a broader 2-day prototype. For the first pass, the MVP focuses on a backend demo that can be explained in interviews rather than a polished product.

**Included now:** FastAPI, Central Data Layer, graph concepts, runbook search, workflow nodes, MCP tool boundary, SSE events, tests, README.

**Deferred:** frontend, real DB persistence, DuckDB OLAP, feedback UI, permission model.

## D2 — Deterministic local data first

The MVP uses local fixtures as the canonical data source for tests and quick demos. PostgreSQL schema and Neo4j Cypher files are included to show how the same domain maps to production-style storage.

**Why:** Interview demos should start reliably without requiring the interviewer to watch database setup fail.

**Interview line:** “For the prototype I made the workflow deterministic, but I kept the repository boundaries aligned with how PostgreSQL and Neo4j adapters would plug in.”

## D3 — Central Data Layer as the agent boundary

The agent does not directly query databases. It calls a central service that composes structured profile data, graph hints, runbook matches, and risk signals.

**Why:** This mirrors AI-native workspace architecture: the agent works through governed tools and curated context, not raw DB access.

## D4 — Neo4j represented by repository plus Cypher seed

The required test suite uses an in-memory graph repository, while `infra/neo4j/seed.cypher` documents the equivalent graph projection.

**Why:** This keeps local tests fast while preserving the interview explanation for graph ontology modeling.

## D5 — LangGraph-style workflow with optional dependency

The MVP implements explicit nodes in Python. The nodes are intentionally named so they map directly to LangGraph nodes. A future pass can wrap them in actual LangGraph `StateGraph` if time allows.

**Why:** The interview signal is understanding orchestration, state, observability, and tool routing. The code should not become blocked by optional package availability.

## D6 — SSE before WebSocket

Use SSE for refund-request event feed.

**Why:** The prototype needs server-to-operator updates, not full bidirectional realtime collaboration. SSE is simpler and sufficient.

## D7 — MCP tools are explicit and narrow

MCP exposes task-level tools such as `get_customer_profile`, `query_related_graph`, and `search_runbook`.

**Why:** MCP is used as a safety and integration boundary. It is not just “another REST API”; it gives agent clients a tool contract.
