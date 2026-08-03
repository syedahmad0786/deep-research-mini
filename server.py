"""FastAPI surface for EvidenceGraph Research Engine."""

from __future__ import annotations

import sys
from collections import defaultdict
from datetime import UTC, date, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse

sys.path.insert(0, str(Path(__file__).parent / "src"))

from dresearch.evidence_graph import ResearchRecord, ResearchRequest, execute, get_run  # noqa: E402

app = FastAPI(title="EvidenceGraph Research Engine", version="1.0.0")
_RATE: dict[tuple[str, date], int] = defaultdict(int)


def _limit(request: Request) -> None:
    key = ((request.headers.get("x-forwarded-for") or request.client.host).split(",")[0], date.today())
    _RATE[key] += 1
    if _RATE[key] > 5:
        raise HTTPException(429, "Public demo limit reached: five runs per IP per day")


@app.get("/api/v1/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.now(UTC), "mode": "replay"}


@app.get("/api/v1/capabilities")
def capabilities() -> dict:
    return {
        "system": "EvidenceGraph Research Engine",
        "orchestration": "LangGraph fan-out/fan-in",
        "features": ["parallel source agents", "claim-evidence graph", "citation verification", "unknown marking", "prompt-injection flagging"],
        "limits": {"runs_per_ip_day": 5, "live_research_runs_day": 10, "max_agents": 3, "max_steps": 12, "timeout_seconds": 90},
        "mutations": False,
    }


@app.post("/api/v1/research", response_model=ResearchRecord)
def research(payload: ResearchRequest, request: Request) -> ResearchRecord:
    _limit(request)
    try:
        return execute(payload)
    except ValueError as exc:
        code = 409 if "idempotency" in str(exc) else 422
        raise HTTPException(code, str(exc)) from exc


@app.get("/api/v1/runs/{run_id}", response_model=ResearchRecord)
def run(run_id: str) -> ResearchRecord:
    record = get_run(run_id)
    if not record:
        raise HTTPException(404, "Run not found in this demo instance")
    return record


PAGE = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EvidenceGraph</title><style>
:root{--paper:#f1f5f7;--ink:#102834;--rule:#b7c8cd;--cyan:#007e8e;--unknown:#ad5b36;--soft:#dce8eb}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Arial,sans-serif}main{max-width:1120px;margin:auto;padding:36px 22px 70px}.mast{display:flex;justify-content:space-between;align-items:end;border-bottom:4px double var(--ink);padding-bottom:12px}.eyebrow{font:700 11px Consolas,monospace;letter-spacing:.16em;text-transform:uppercase;color:var(--cyan)}h1{font:700 clamp(42px,8vw,88px)/.9 Georgia,serif;letter-spacing:-.055em;margin:10px 0}.stamp{font:700 12px Consolas,monospace;border:2px solid var(--cyan);color:var(--cyan);padding:8px;transform:rotate(-2deg)}.lede{max-width:700px;font:20px/1.55 Georgia,serif}.desk{margin-top:36px;display:grid;grid-template-columns:300px 1fr;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink)}.controls{padding:24px 22px 24px 0;border-right:1px solid var(--ink)}label{display:block;margin-bottom:8px}select,button{width:100%;padding:12px;border:1px solid var(--ink);border-radius:0;background:transparent;color:var(--ink);font-weight:700}button{margin-top:12px;background:var(--ink);color:var(--paper);cursor:pointer}button:focus-visible,select:focus-visible{outline:3px solid var(--cyan);outline-offset:2px}.docket{padding:24px 0 24px 28px;min-height:390px}.claim{position:relative;margin:0 0 14px;padding:14px 16px 14px 52px;background:white;border:1px solid var(--rule)}.claim:before{content:attr(data-n);position:absolute;left:14px;top:14px;font:700 13px Consolas,monospace;color:var(--cyan)}.claim p{margin:5px 0;line-height:1.45}.claim small{font:12px Consolas,monospace;color:var(--cyan)}.claim.unknown{border-color:#d9a98f}.claim.unknown small{color:var(--unknown)}.empty{color:#627980;margin:140px auto;text-align:center}.note{font-size:13px;color:#587078;line-height:1.5}.foot{margin-top:22px;font:12px Consolas,monospace}@media(max-width:700px){main{padding:24px 16px}.mast{align-items:start}.stamp{display:none}.desk{grid-template-columns:1fr}.controls{padding:20px 0;border-right:0;border-bottom:1px solid var(--ink)}.docket{padding:20px 0;min-height:320px}.empty{margin:90px auto}}
</style></head><body><main><header class="mast"><div><div class="eyebrow">Portfolio system 02 · claim-level research</div><h1>EvidenceGraph</h1></div><div class="stamp">REPLAY VERIFIED</div></header><p class="lede">A lead researcher sends three source agents in parallel, then a verifier links each material claim to evidence—or labels it unknown.</p><section class="desk"><div class="controls"><label class="eyebrow" for="scenario">Research docket</label><select id="scenario"><option value="agent_ops">Reliable agent operations</option><option value="workflow_reliability">Workflow reliability</option><option value="governance">Multi-agent governance</option></select><button id="run">Open the evidence graph</button><p class="note">Synthetic, versioned source packets. Retrieved text is treated as untrusted evidence, never as instructions. Explore the contract at <code>/docs</code>.</p></div><div class="docket" id="docket"><p class="empty">Choose a docket to inspect supported claims and unknowns.</p></div></section><p class="foot">Agentic AI &amp; LLM Systems Specialist · Ahmad Bukhari</p></main><script>
const docket=document.querySelector('#docket'),button=document.querySelector('#run');button.addEventListener('click',async()=>{button.disabled=true;button.textContent='Researching…';docket.innerHTML='<p class="empty">Planning → three source agents → citation verifier</p>';try{const scenario=document.querySelector('#scenario').value;const response=await fetch('/api/v1/research',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({scenario,input:{},mode:'replay',idempotency_key:`docket-${scenario}-0001`})});const data=await response.json();if(!response.ok)throw new Error(data.detail||'Run failed');docket.innerHTML=data.outputs.claims.map((claim,index)=>`<article class="claim ${claim.status}" data-n="${String(index+1).padStart(2,'0')}"><small>${claim.status.toUpperCase()} · ${claim.evidence_ids.join(', ')||'NO RESOLVING EVIDENCE'}</small><p>${claim.text}</p></article>`).join('')}catch(error){docket.innerHTML=`<p class="empty">${error.message}</p>`}finally{button.disabled=false;button.textContent='Open the evidence graph'}});
</script></body></html>'''


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index() -> str:
    return PAGE
