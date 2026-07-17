<p align="center"><img src="./assets/banner.svg" alt="deep-research-mini" width="1000"/></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/architecture-Anthropic_multi--agent_research-D97757?logo=anthropic&logoColor=white" alt="Anthropic"/>
  <img src="https://img.shields.io/badge/subagents-parallel,_own_contexts-7ee787" alt="Parallel"/>
  <img src="https://img.shields.io/badge/Ollama-local_&_free-000000?logo=ollama&logoColor=white" alt="Ollama"/>
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT"/>
</p>

> ✅ **Verified end-to-end** on Windows with local Ollama (`llama3.1`) — outputs and artifacts below are from real runs.


**deep-research-mini** reproduces the architecture Anthropic described in
**[How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)**
(June 2025) — the system behind Claude's Research feature — at a scale that
runs free on a laptop:

1. a **lead agent** decomposes the query into independent research angles,
2. **parallel subagents** search the web, choose what to read, and act as
   *intelligent filters* — each with its own context window,
3. findings go to **external memory** (a JSONL file, not anyone's context),
4. the lead **synthesizes** a report where every finding carries its source URL.

Anthropic's headline result was that a multi-agent system beat single-agent
Claude by 90%+ on internal research evals — the win comes from parallel
context windows, not from any single smarter model. That's exactly the part
a local 8B setup can demonstrate.

```mermaid
flowchart LR
    Q[query] --> L[lead agent<br/>plan 2-3 angles]
    L --> S1[subagent · angle 1<br/>search → read → filter]
    L --> S2[subagent · angle 2]
    L --> S3[subagent · angle 3]
    S1 & S2 & S3 --> M[(external memory<br/>research_memory.jsonl)]
    M --> Y[lead synthesizes<br/>cited report.md]

    style L stroke:#D97757,stroke-width:2px
    style M stroke:#7ee787,stroke-width:2px
```

## Quickstart

```bash
pip install -r requirements.txt
ollama pull llama3.1        # or set GROQ_API_KEY

python cli.py "state of local-first LLM tooling in 2026"
```

```text
▸ lead planned 3 angles: runtimes | models | developer tooling
▸ [runtimes] 5 search results
▸ [runtimes] read https://ollama.com/blog/...
▸ [models] findings written to memory (41s)
▸ lead synthesized final report
Report → report.md · memory → research_memory.jsonl
```

Real, unedited report from a verified run: [`examples/sample_report.md`](./examples/sample_report.md)

## Faithful-to-the-post details

- **Subagents filter, they don't dump** — each returns 3-6 findings with
  mandatory source URLs, not raw page text
- **Memory outlives context** — the lead never sees pages, only findings;
  `research_memory.jsonl` is inspectable after every run
- **Parallelism is real** — a `ThreadPoolExecutor`, not sequential calls in
  a loop wearing a trench coat

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_MODEL` | `llama3.1` | All agents (default provider) |
| `GROQ_API_KEY` | — | Switch to Groq free tier |

## Honest scope note

The production system adds heuristics this mini omits: effort-scaling rules,
tool-choice guidance, citation verification passes, and evaluator-driven
prompt iteration. The architecture — orchestrator, parallel filtered
subagents, external memory — is the part that transfers, and it's all here.

---

<p align="center">Built by <a href="https://github.com/syedahmad0786">Ahmad Bukhari</a> — AI &amp; Automation Architect · <i>agentic systems that run real businesses, not just demos</i></p>
