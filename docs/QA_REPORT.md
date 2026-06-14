# QA Report

## Scope Verified

This QA pass covers the LangGraph/Gemini recommendation-writer upgrade and container-first Docker Compose packaging for the AI Commerce Ops Agent prototype.

## Automated Tests

Command:

```bash
uv run --extra dev --extra llm python -m pytest -q
```

Result:

```text
14 passed, 2 warnings in 0.20s
```

Warnings observed:

```text
LangChainPendingDeprecationWarning from langgraph cache serialization defaults.
StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
```

These warnings come from dependency internals and do not block the demo.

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

## Container Compose Check

Commands:

```bash
docker-compose config
docker-compose build api
docker-compose up -d
```

Result:

```text
docker-compose config ok
api image built successfully
api/postgres/neo4j containers started; api and postgres reported healthy
```

Composed-stack smoke check:

```bash
python - <<'PY'
import json, urllib.request
print(urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=5).read().decode())
req=urllib.request.Request(
    'http://127.0.0.1:8000/agent/analyze-customer',
    data=json.dumps({
        'customer_id': 'C-1003',
        'query': 'Customer C-1003 requested another refund. Check risk and suggest next action.',
    }).encode(),
    headers={'content-type': 'application/json'},
    method='POST',
)
resp=json.loads(urllib.request.urlopen(req, timeout=10).read())
print(resp['recommendation']['next_action'])
print(resp['workflow_trace'])
PY
```

Observed output:

```text
{"status":"ok"}
manual_review_before_refund
['classify_intent', 'load_structured_profile', 'query_graph_context', 'search_runbooks', 'score_risk', 'create_recommendation', 'log_agent_usage']
```

Cleanup command run after verification:

```bash
docker-compose down
```

Note: this local machine has the legacy `docker-compose` command available; README documents the modern `docker compose` command, which is the expected path on current Docker Desktop installs.

## Acceptance Criteria Evidence

- Docs exist:
  - `docs/PROJECT_BRIEF.md`
  - `docs/CREATOR_HANDOFF.md`
  - `docs/IMPLEMENTATION_PLAN.md`
  - `docs/DECISIONS.md`
  - `README.md`
  - `docs/QA_REPORT.md`
- `POST /agent/analyze-customer` is covered by `tests/test_api.py`.
- Compose packaging is verified with `Dockerfile`, `.dockerignore`, `docker-compose.yml`, and `.env.example`.
- Compose runtime includes `api`, `postgres`, and `neo4j` services; API health and analyze flow were smoke-checked from the composed stack.
- Analyze response fields are covered by `tests/test_api.py` and `tests/test_agent_workflow.py`.
- LangGraph workflow shape, config defaults, compatibility wrapper logging, and LLM writer prompt behavior are covered by `tests/test_langgraph_workflow.py`.
- `POST /events/refund-request` is covered by `tests/test_api.py`.
- SSE formatting id/event/retry/data is covered by `tests/test_api.py`.
- MCP tool functions are covered by `tests/test_mcp_tools.py`.
- Central Data Layer behavior is covered by `tests/test_central_data_layer.py`.
- Graph relationship query behavior is covered by `tests/test_graph_repository.py`.
- Runbook retrieval behavior is covered by `tests/test_runbook_repository.py`.

## Remaining Limitations

- PostgreSQL and Neo4j are represented by local repository boundaries and schema/Cypher artifacts; production adapters are not implemented in this MVP.
- Runbook search uses deterministic keyword scoring rather than embeddings.
- Gemini recommendation writing is optional and requires a local `GOOGLE_API_KEY`; tests use a fake model and do not call a live model.
- MCP server requires optional `mcp` dependency, but tool functions are implemented and tested directly.
