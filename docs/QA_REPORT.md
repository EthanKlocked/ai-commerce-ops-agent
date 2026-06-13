# QA Report

## Scope Verified

This QA pass covers the 1-day MVP implementation for the AI Commerce Ops Agent prototype.

## Automated Tests

Command:

```bash
uv run --extra dev pytest -q
```

Result:

```text
10 passed, 1 warning in 0.17s
```

Warning observed:

```text
StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
```

This warning is from the FastAPI/Starlette test dependency path and does not block the MVP demo.

## Smoke Check

Started the app with:

```bash
uv run uvicorn commerce_ops_agent.api.app:create_app --factory --host 127.0.0.1 --port 8013
```

Checked health and analysis flow with a Python urllib script.

Observed output:

```text
{"status":"ok"}
manual_review_before_refund
classify_intent,load_structured_profile,query_graph_context,search_runbooks,score_risk,create_recommendation,log_agent_usage
```

## Acceptance Criteria Evidence

- Docs exist:
  - `docs/PROJECT_BRIEF.md`
  - `docs/CREATOR_HANDOFF.md`
  - `docs/IMPLEMENTATION_PLAN.md`
  - `docs/DECISIONS.md`
  - `README.md`
  - `docs/QA_REPORT.md`
- `POST /agent/analyze-customer` is covered by `tests/test_api.py`.
- Analyze response fields are covered by `tests/test_api.py` and `tests/test_agent_workflow.py`.
- Workflow trace node order is covered by `tests/test_agent_workflow.py`.
- `POST /events/refund-request` is covered by `tests/test_api.py`.
- SSE formatting id/event/retry/data is covered by `tests/test_api.py`.
- MCP tool functions are covered by `tests/test_mcp_tools.py`.
- Central Data Layer behavior is covered by `tests/test_central_data_layer.py`.
- Graph relationship query behavior is covered by `tests/test_graph_repository.py`.
- Runbook retrieval behavior is covered by `tests/test_runbook_repository.py`.

## Remaining Limitations

- PostgreSQL and Neo4j are represented by local repository boundaries and schema/Cypher artifacts; production adapters are not implemented in this MVP.
- Runbook search uses deterministic keyword scoring rather than embeddings.
- LangGraph is represented as explicit node-based Python workflow; actual `langgraph` package integration is deferred.
- MCP server requires optional `mcp` dependency, but tool functions are implemented and tested directly.
