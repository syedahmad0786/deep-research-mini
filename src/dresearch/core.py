"""deep-research-mini — Anthropic's multi-agent research architecture, small.

Lead agent plans research angles → parallel subagents search & read the web,
writing findings to external memory → lead synthesizes a cited report.
The three load-bearing ideas from the engineering post:
  1. an orchestrator that decomposes and delegates,
  2. subagents as intelligent filters with their OWN context windows,
  3. external memory so no single context holds everything.
"""

from __future__ import annotations

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from langchain_core.messages import HumanMessage, SystemMessage

UA = "Mozilla/5.0 (compatible; DeepResearchMini/0.1; +https://github.com/syedahmad0786/deep-research-mini)"


def get_llm(temperature: float = 0.2):
    if os.getenv("OPENROUTER_API_KEY"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            api_key=os.environ["OPENROUTER_API_KEY"],
            base_url="https://openrouter.ai/api/v1",
            model=os.getenv("OPENROUTER_MODEL", "openrouter/free"),
            temperature=temperature,
        )
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq

        return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                        temperature=temperature)
    from langchain_ollama import ChatOllama

    return ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"),
                      temperature=temperature,
                      num_ctx=int(os.getenv("OLLAMA_NUM_CTX", "8192")))


def _json(raw: str) -> dict:
    m = re.search(r"\{.*\}", raw, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            pass
    return {}


# ------------------------------------------------------------------ web tools
def search_web(query: str, k: int = 5) -> list[dict]:
    if os.getenv("TAVILY_API_KEY"):
        try:
            response = httpx.post(
                "https://api.tavily.com/search",
                json={"api_key": os.environ["TAVILY_API_KEY"], "query": query, "max_results": k},
                timeout=15,
            )
            response.raise_for_status()
            return [
                {"title": item.get("title", ""), "body": item.get("content", ""), "href": item.get("url", "")}
                for item in response.json().get("results", [])
            ]
        except Exception:  # noqa: BLE001
            return []
    from duckduckgo_search import DDGS

    try:
        with DDGS() as ddgs:
            return list(ddgs.text(query, max_results=k))
    except Exception:  # noqa: BLE001
        return []


def fetch_page(url: str, budget: int = 5000) -> str:
    try:
        with httpx.Client(follow_redirects=True, headers={"User-Agent": UA},
                          timeout=15) as client:
            html = client.get(url).text
        soup = BeautifulSoup(html, "html.parser")
        for t in soup(["script", "style", "noscript", "nav", "footer"]):
            t.decompose()
        return re.sub(r"\s+", " ", soup.get_text(" ")).strip()[:budget]
    except Exception:  # noqa: BLE001
        return ""


# ------------------------------------------------------------------- memory
@dataclass
class Memory:
    """External memory: findings live on disk, not in anyone's context."""

    path: Path = Path("research_memory.jsonl")
    notes: list[dict] = field(default_factory=list)

    def write(self, note: dict) -> None:
        self.notes.append(note)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(note) + "\n")


# -------------------------------------------------------------------- agents
PLAN_SYSTEM = (
    "You are the lead researcher. Decompose the query into 2-3 DISTINCT "
    "research angles that can be investigated independently and in parallel. "
    'Reply with ONLY JSON: {"angles": [{"name": "...", "search_query": "..."}]}'
)

WORKER_SYSTEM = (
    "You are a research subagent investigating ONE angle. From the search "
    "results and page excerpts, write 3-6 factual findings. Each finding MUST "
    "end with its source URL in parentheses. If sources conflict or are thin, "
    "say so. Reply with ONLY the findings, one per line, starting with '- '."
)

SYNTH_SYSTEM = (
    "You are the lead researcher writing the final report from your "
    "subagents' findings (each finding cites its source URL). Write Markdown: "
    "## Summary (3-4 sentences), ## Findings by angle, ## Sources (numbered, "
    "deduplicated URLs). Use ONLY the findings — no outside knowledge."
)


def plan(query: str, trace) -> list[dict]:
    reply = get_llm(0.1).invoke([SystemMessage(content=PLAN_SYSTEM),
                                 HumanMessage(content=query)])
    angles = _json(reply.content).get("angles", [])[:3]
    if not angles:
        angles = [{"name": "general", "search_query": query}]
    trace(f"lead planned {len(angles)} angles: " + " | ".join(a["name"] for a in angles))
    return angles


def research_worker(angle: dict, memory: Memory, trace) -> None:
    t0 = time.time()
    results = search_web(angle["search_query"], k=5)
    trace(f"[{angle['name']}] {len(results)} search results")
    pages = []
    for r in results[:2]:
        url = r.get("href") or r.get("url", "")
        text = fetch_page(url)
        if text:
            pages.append((url, text))
            trace(f"[{angle['name']}] read {url[:60]}")
    snippets = "\n".join(f"- {r.get('title','')}: {r.get('body','')[:200]} "
                         f"({r.get('href', r.get('url',''))})" for r in results)
    excerpts = "\n\n".join(f"[{u}]\n{t[:2500]}" for u, t in pages) or "none fetched"
    reply = get_llm(0.2).invoke([
        SystemMessage(content=WORKER_SYSTEM),
        HumanMessage(content=f"Angle: {angle['name']}\n\nSearch results:\n{snippets}"
                             f"\n\nPage excerpts:\n{excerpts}"),
    ])
    memory.write({"angle": angle["name"], "findings": reply.content,
                  "duration_s": round(time.time() - t0, 1)})
    trace(f"[{angle['name']}] findings written to memory ({time.time()-t0:.0f}s)")


def synthesize(query: str, memory: Memory, trace) -> str:
    notes = "\n\n".join(f"### Angle: {n['angle']}\n{n['findings']}" for n in memory.notes)
    reply = get_llm(0.2).invoke([SystemMessage(content=SYNTH_SYSTEM),
                                 HumanMessage(content=f"Query: {query}\n\n{notes}")])
    trace("lead synthesized final report")
    return reply.content


def run_research(query: str, trace=print) -> str:
    memory = Memory()
    memory.path.unlink(missing_ok=True)
    angles = plan(query, trace)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda a: research_worker(a, memory, trace), angles))
    return synthesize(query, memory, trace)
