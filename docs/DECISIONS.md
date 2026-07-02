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

## D5 — Code-defined LangGraph workflow with optional Gemini writer

The workflow now runs through a compiled LangGraph `StateGraph`. The graph topology is code-defined through a factory, and runtime switches such as provider, model name, temperature, graph backend, and LLM enablement are injected via environment config.

**Why:** This keeps the decision path explicit enough for backend debugging while allowing Gemini to write the final operator-facing recommendation from a prepared evidence packet. The default path stays deterministic when no API key is present.

## D6 — SSE before WebSocket

Use SSE for refund-request event feed.

**Why:** The prototype needs server-to-operator updates, not full bidirectional realtime collaboration. SSE is simpler and sufficient.

## D7 — MCP tools are explicit and narrow

MCP exposes task-level tools such as `get_customer_profile`, `query_related_graph`, and `search_runbook`.

**Why:** MCP is used as a safety and integration boundary. It is not just “another REST API”; it gives agent clients a tool contract.

## D8 — Container-first local and deploy packaging

Package both the API server and Neo4j with Docker Compose rather than containerizing Neo4j alone.

**Why:** `docker compose up --build` should provide a reproducible local demo path, while the same API container image becomes a stable deployment unit. This reduces host Python/Node/runtime drift and makes reviewer/interviewer execution easier.

**Implementation note:** Keep secrets out of the repository. Provide `.env.example`; use compose service networking (`bolt://neo4j:7687`) for API-to-Neo4j connectivity inside containers.
