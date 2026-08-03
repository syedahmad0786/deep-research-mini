# EvidenceGraph Research Engine

A multi-agent research system that produces a claim-to-evidence graph, checks every material citation, and marks unsupported claims as unknown instead of filling the gap with confident prose.

**Portfolio role:** Agentic AI & LLM Systems Specialist
**Status:** public demo verified on Vercel on 2026-08-03
**Live demo:** https://evidencegraph-research.vercel.app
**Verified runtime commit:** `758c2250b26c658911389076c6399b4ec673466a`
**Safety:** synthetic replay by default, prompt-injection flags, claim-level provenance

## What this proves

- Real LangGraph parallel fan-out and fan-in with three source agents.
- RAG-style retrieval records with source, locator, time, excerpt, and content hash.
- Claim-level citation resolution and explicit uncertainty.
- Prompt-injection detection inside retrieved content.
- A deterministic replay path when Tavily or a free model is unavailable.

![System context](diagrams/system-context.svg)

## Three-minute walkthrough

1. Choose a golden research scenario.
2. Watch three source agents run in parallel and feed the shared claim graph.
3. Expand a claim to see the exact evidence identifiers that support it.
4. Run the unsupported-claim scenario and confirm the output says `unknown`.
5. Inspect `/docs` or run the Postman collection against the same contract.

## Verified evaluation

| Check | Result |
|---|---:|
| Golden research scenarios | 3/3 pass |
| Material claims with resolvable evidence | 100% |
| Unsupported claims identified | 100% |
| Prompt-injection fixture flagged | Pass |
| External mutations | 0 |

Full evidence: [evaluations/REPORT.md](evaluations/REPORT.md).

## Run locally

```powershell
uv sync
uv run uvicorn server:app --reload
uv run python -m unittest discover -s tests -v
```

Open `http://127.0.0.1:8000`, `/docs`, or `/openapi.json`.

## API

- `GET /api/v1/health`
- `GET /api/v1/capabilities`
- `POST /api/v1/research`
- `GET /api/v1/runs/{run_id}`
- `GET /openapi.json`

The generated OpenAPI document is the API source of truth. See [SYSTEM-GUIDE.md](SYSTEM-GUIDE.md) for agent responsibilities, data flow, choices, security, deployment, and limitations.

## Repository map

- `src/dresearch/evidence_graph.py`: graph, source agents, evidence, claims, and verification.
- `src/dresearch/core.py`: optional live-provider adapters.
- `server.py`: typed API and responsive research demo.
- `tests/`: grounding, uncertainty, and injection checks.
- `diagrams/`, `postman/`, `evaluations/`: architecture and reproducible proof.
