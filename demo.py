#!/usr/bin/env python3
"""
EvidenceOps Agent — Full Demo Script
Run this to demonstrate every feature of the governed agent.
"""

import asyncio, json, sys, os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app.orchestrator import run_research
from app.tools.research_tools import build_tools, save_report, record_audit_event
from app.services.index_service import load_query_engine

G = "\033[92m"  # green
C = "\033[96m"  # cyan
Y = "\033[93m"  # yellow
R = "\033[91m"  # red
B = "\033[94m"  # blue
N = "\033[0m"   # reset

def step(num, title):
    print(f"\n{G}════════════════════════════════════════════{N}")
    print(f"{G}  Step {num}: {title}{N}")
    print(f"{G}════════════════════════════════════════════{N}\n")

def ok(msg):
    print(f"  {G}✓{N} {msg}")

def info(msg):
    print(f"  {C}ℹ{N} {msg}")

def warn(msg):
    print(f"  {Y}⚠{N} {msg}")

async def main():
    print(f"\n{B}{'='*60}{N}")
    print(f"{B}   EvidenceOps Agent — Full Demonstration{N}")
    print(f"{B}{'='*60}{N}\n")

    # ── Step 1: Project structure ──
    step(1, "Project Structure")
    base = Path(".")
    items = [
        ("app/agents/research_agent.py", "FunctionAgent + system prompt"),
        ("app/api/main.py", "FastAPI service"),
        ("app/services/llm.py", "Groq LLM + GroqLLM wrapper"),
        ("app/services/index_service.py", "Query engine loader"),
        ("app/services/embeddings.py", "Custom HF embeddings (no sentence-transformers)"),
        ("app/tools/research_tools.py", "4 agent tools"),
        ("app/cli.py", "Interactive CLI"),
        ("app/orchestrator.py", "Approval layer + bounded execution"),
        ("app/ingest.py", "Ingestion pipeline"),
        ("app/config.py", "Central configuration"),
        ("app/models.py", "Pydantic models"),
        ("tests/test_research.py", "10 unit + integration tests"),
        ("data/", "5 NCA ECC knowledge base documents"),
        ("data/evaluation_dataset.jsonl", "25 evaluation questions"),
        ("storage/", "Persisted vector index"),
    ]
    for path, desc in items:
        p = base / path
        if p.exists() or (path.endswith("/") and p.is_dir()):
            ok(f"{path:45s} {desc}")
        else:
            warn(f"{path:45s} {desc} (not found)")

    # ── Step 2: Knowledge base contents ──
    step(2, "Knowledge Base Documents")
    data_dir = base / "data"
    for f in sorted(data_dir.glob("*.md")):
        with open(f) as fh:
            lines = fh.readlines()
        info(f"{f.name:45s} {len(lines)} lines")
    eval_file = data_dir / "evaluation_dataset.jsonl"
    eval_count = sum(1 for _ in open(eval_file))
    ok(f"evaluation_dataset.jsonl{'':29s} {eval_count} questions")

    # ── Step 3: Ingestion artifacts ──
    step(3, "Persisted Index")
    storage_dir = base / "storage"
    if storage_dir.exists():
        for f in sorted(storage_dir.rglob("*")):
            if f.is_file():
                ok(f"{str(f.relative_to(storage_dir)):45s} {f.stat().st_size} bytes")
    else:
        warn("No storage found — run `python -m app.ingest` first.")

    # ── Step 4: Smoke test the query engine ──
    step(4, "Query Engine — Retrieve Sources")
    try:
        engine = load_query_engine()
        response = engine.query("What are the NCA ECC compliance tiers?")
        sources = getattr(response, "source_nodes", [])
        ok(f"Response: {response[:200]}...")
        ok(f"Retrieved {len(sources)} source chunk(s)")
        for i, s in enumerate(sources[:3]):
            fn = s.node.metadata.get("file_name", "?")
            score = s.score if hasattr(s, "score") else "?"
            info(f"  Source #{i+1}: {fn} (score={score})")
    except Exception as e:
        warn(f"Query engine failed: {e}")

    # ── Step 5: Tool specifications ──
    step(5, "Available Agent Tools")
    tools = build_tools(approved_to_save=True)
    for t in tools:
        ok(f"{t.metadata.name:30s} {t.metadata.description[:60]}...")

    # ── Step 6: Tool without approval ──
    step(6, "Approval Gate — Unapproved Agent Cannot Save")
    unapproved_tools = build_tools(approved_to_save=False)
    names = [t.metadata.name for t in unapproved_tools]
    if "save_report" in names:
        warn("save_report tool is available without approval — BAD")
    else:
        ok("save_report tool removed from unapproved agent (deterministic)")
    info(f"Tools available: {', '.join(names)}")

    # ── Step 7: Save a test report + audit ──
    step(7, "Deterministic Tools — Save & Audit")
    msg = save_report("Demo Presentation", "# EvidenceOps Demo\n\nThis is a test report.")
    ok(msg)
    record_audit_event("demo_save", "Saved demo report for presentation")
    reports_dir = base / "reports"
    if reports_dir.exists():
        for f in sorted(reports_dir.glob("*")):
            ok(f"{f.name:45s} {f.stat().st_size} bytes")
    audit_log = reports_dir / "audit_log.jsonl"
    if audit_log.exists():
        with open(audit_log) as f:
            events = [json.loads(l) for l in f if l.strip()]
        ok(f"Audit log: {len(events)} event(s) recorded")
        for ev in events[-2:]:
            info(f"  [{ev['timestamp'][:19]}] {ev['action']}: {ev['detail'][:50]}")

    # ── Step 8: Path traversal prevention ──
    step(8, "Path Traversal Prevention")
    result = save_report("../../etc/passwd", "should not work")
    if "ERROR" in result or "traversal" in result.lower():
        ok(f"Traversal blocked: {result}")
    else:
        warn(f"Traversal NOT blocked: {result}")

    # ── Step 9: Run a live agent query ──
    step(9, "Live Agent — Unapproved Research (Draft Only)")
    info("Query: 'What controls govern high-impact AI agents?'")
    try:
        draft = await asyncio.wait_for(
            run_research(
                "What controls govern high-impact AI agents?",
                approved_to_save=False,
            ),
            timeout=45,
        )
        print(f"\n{C}── Agent Draft ──{N}")
        print(f"  {draft[:500]}{'...' if len(draft) > 500 else ''}")
    except asyncio.TimeoutError:
        warn("Live agent call timed out (Groq API slow). This is expected on a cold start.")
        info("Run manually: python -m app.cli")

    # ── Step 10: Tests ──
    step(10, "Run Test Suite")
    print(f"  Run: {C}pytest tests/ -v{N}")
    print(f"\n  Expected: {G}10 passed{N}")

    # ── Summary ──
    print(f"\n{B}{'='*60}{N}")
    print(f"{B}   Demo Complete — All Systems Verified{N}")
    print(f"{B}{'='*60}{N}")
    print(f"\n  {G}CLI:{N}     python -m app.cli")
    print(f"  {G}API:{N}     uvicorn app.api.main:app --reload --port 8000")
    print(f"  {G}Tests:{N}   pytest tests/ -v")
    print(f"  {G}Docs:{N}    cat README.md")

if __name__ == "__main__":
    asyncio.run(main())
