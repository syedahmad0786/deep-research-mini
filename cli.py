"""deep-research-mini CLI.

Usage:
    python cli.py "state of local-first LLM tooling in 2026"
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import typer
from rich.console import Console

from dresearch.core import run_research

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def research(
    query: str = typer.Argument(..., help="Research question"),
    out: Path = typer.Option(Path("report.md"), help="Report path"),
) -> None:
    """Lead agent plans → parallel subagents research → cited report."""
    report = run_research(query, trace=lambda m: console.print(f"[dim]▸ {m}[/dim]"))
    out.write_text(report, encoding="utf-8")
    console.print(report[:1500])
    console.print(f"\n[bold green]Report →[/bold green] {out} · memory → research_memory.jsonl")


if __name__ == "__main__":
    app()
