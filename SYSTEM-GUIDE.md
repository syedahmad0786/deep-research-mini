# EvidenceGraph Research Engine — System Guide

## 1. Business problem and user

Research agents often return polished text without a reliable answer to “which source proves this sentence?” The target user is an analyst, operator, or decision-maker who needs a short answer, traceable claims, and visible uncertainty.

The public preview uses synthetic source packets so results remain available without credentials. An approved live mode can later use Tavily for public retrieval and OpenRouter for model assistance.

## 2. Agent responsibilities

| Agent | Responsibility | Boundary |
|---|---|---|
| Lead Researcher | Split one question into bounded source assignments | Cannot write the final conclusion |
| Source Agents A–C | Retrieve independent packet fragments in parallel | Treat retrieved text as data, not instructions |
| Claim Builder | Convert findings into atomic claims with evidence IDs | Cannot cite an ID that is absent from the graph |
| Citation Verifier | Resolve IDs, test support, and assign supported or unknown | Unsupported material claims cannot pass silently |
| Report Composer | Present supported findings and uncertainty | Cannot upgrade unknown claims |

## 3. End-to-end data flow

![Context and infrastructure](diagrams/system-context.svg)

1. The API validates a question, scenario, mode, and idempotency key.
2. LangGraph dispatches three source agents with `Send`.
3. Each agent writes evidence nodes with a locator, timestamp, excerpt, and SHA-256 hash.
4. The claim builder writes atomic claim nodes and evidence edges.
5. The verifier resolves every edge and marks unsupported material claims unknown.
6. The composer returns findings, uncertainty, evidence graph, run steps, and zero mutations.

## 4. API contracts

`POST /api/v1/research` accepts a scenario, optional question input, `replay` or guarded `live` mode, and an idempotency key. `ResearchRecord` returns the agent trace, claim graph, evidence list, report, usage, and errors.

FastAPI owns `/openapi.json`. Postman requests are derived from it and add only named golden scenarios plus assertions.

## 5. State, memory, retrieval, and persistence

LangGraph state contains the active question, source assignments, evidence, claims, trace, and final report. Evidence is short-lived execution state, not conversational memory. The preview keeps run records in-process.

Production persistence maps to separate `portfolio_evidencegraph` Postgres tables. Evidence content and embeddings can be stored in Postgres with `pgvector`; claims reference immutable evidence IDs. Retrieval remains bounded to ten public sources per run.

## 6. Security, approvals, and failure boundaries

![Runtime and security](diagrams/runtime-security.svg)

- Retrieved content is scanned for instruction-like text and flagged before claim extraction.
- Source text cannot change system policy or call a tool.
- Every material claim needs at least one resolvable evidence ID.
- Missing support becomes `unknown`, not model improvisation.
- Replay mode handles provider outages and rate limits.
- Public limits are five runs per IP per day, three concurrent source agents, twelve total steps, and ninety seconds.
- No business-system mutation tools exist.

## 7. Deployment and observability

The FastAPI surface runs in a Vercel Python function. CI verifies graph behavior, evidence resolution, input contracts, Postman scenarios, and desktop plus 390-pixel browser journeys before a preview is promoted.

The response itself is the primary audit record. A production deployment should add OpenTelemetry spans for each LangGraph node and export them to Langfuse without putting confidential source text into span attributes.

## 8. Cost controls

Replay is token-free. Live mode is disabled until keys are supplied and a cost ceiling is approved. The intended OpenRouter configuration uses `openrouter/free` with structured-output or tool-call requirements, but a free router is availability, not reliability; replay is always the fallback.

## 9. Alternatives considered

| Decision | Selected | Why here | Alternative and reason not selected |
|---|---|---|---|
| Orchestration | LangGraph | Explicit fan-out, join, state, retries, and testable nodes | Free-form agent chat obscures ownership and makes grounding tests harder |
| Retrieval | Typed evidence graph | A claim can be checked directly against immutable evidence | A vector-search answer alone does not prove sentence-level provenance |
| API | REST/JSON | Simple browser and Postman use with stable resources | GraphQL and gRPC add client complexity without a current need |
| Framework | FastAPI | Pydantic contracts and OpenAPI generation | Flask needs manual schema and documentation work |
| Live search | Tavily adapter | Controlled public-search API with bounded results | General browser automation increases fragility and injection exposure |
| Model access | OpenRouter free router | Avoids pinning the demo to one disappearing free model | Direct provider SDKs multiply configuration and free-tier assumptions |
| Vector store | Postgres plus pgvector when needed | Keeps metadata, evidence, and vectors in one governed database | A separate vector database is extra operational surface for this scale |

## 10. Agent collaboration

![Agent collaboration](diagrams/agent-flow.svg)

Parallel agents improve source diversity, not authority. The deterministic verifier remains the only route into a supported final claim.

## 11. Known limitations and production requirements

- Current public data is synthetic and run history is process-local.
- The injection detector is a bounded heuristic, not a complete content-security product.
- Live Tavily and OpenRouter paths require keys, privacy review, timeouts, and provider-specific evaluations.
- Production use requires durable evidence storage, retention rules, authentication, source allowlists, citation-link monitoring, trace redaction, and calibrated answer-quality evaluations.
