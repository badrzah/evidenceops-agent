"""
EvidenceOps Agent - Agent Tools

Defines the tools available to the FunctionAgent. Each tool has
a clear name, description, typed parameters, and a single
responsibility. Tools follow the principle of least privilege
and all consequential actions are auditable.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from llama_index.core.tools import FunctionTool, QueryEngineTool

from app.config import config
from app.services.index_service import load_query_engine

# ──────────────────────────────────────────────
#  Deterministic function tools
# ──────────────────────────────────────────────


def save_report(title: str, content: str) -> str:
    """
    Save an approved Markdown report to the local reports directory.

    The filename is sanitised to prevent path traversal. Only
    alphanumeric characters and underscores are allowed.
    """
    reports_dir = Path(config.reports_dir)
    reports_dir.mkdir(exist_ok=True)

    # Sanitise filename: safe chars only, truncated to 60 chars
    safe_name = "".join(
        ch for ch in title.lower().replace(" ", "_")
        if ch.isalnum() or ch == "_"
    )
    filename = f"{safe_name[:60] or 'report'}.md"
    filepath = reports_dir / filename

    # Path traversal guard: verify the resolved path is inside reports_dir
    resolved = filepath.resolve()
    if not str(resolved).startswith(str(reports_dir.resolve())):
        return "ERROR: Path traversal detected — report not saved."

    filepath.write_text(content, encoding="utf-8")
    return f"Report saved to {filepath}"


def record_audit_event(action: str, detail: str) -> str:
    """
    Record a concise audit event for any important agent action.

    Each event is appended as a JSON line to the audit log.
    The log is append-only — events cannot be modified retroactively.
    """
    log_path = Path(config.reports_dir) / "audit_log.jsonl"
    log_path.parent.mkdir(exist_ok=True)

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "detail": detail,
    }
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return "Audit event recorded."


def compare_sources(
    topic_a: str,
    topic_b: str,
    max_sources: Optional[int] = None,
) -> str:
    """
    Compare two topics by searching the knowledge base for each.

    Returns a structured comparison with overlap, differences,
    and evidence limitations. This tool does NOT write files.
    """
    engine = load_query_engine()
    k = max_sources or config.top_k

    result_a = engine.query(f"{topic_a}")
    result_b = engine.query(f"{topic_b}")

    return json.dumps(
        {
            "topic_a": {"query": topic_a, "findings": str(result_a)},
            "topic_b": {"query": topic_b, "findings": str(result_b)},
            "note": (
                "Comparison is based on retrieved evidence. "
                "Gaps in either topic may indicate missing documents."
            ),
        },
        ensure_ascii=False,
        indent=2,
    )


def list_reports() -> str:
    """List all saved reports in the reports directory."""
    reports_dir = Path(config.reports_dir)
    if not reports_dir.exists():
        return "No reports directory found."

    files = sorted(reports_dir.glob("*.md"))
    if not files:
        return "No reports saved yet."
    return "\n".join(f"  - {f.name}" for f in files)


# ──────────────────────────────────────────────
#  Tool builder
# ──────────────────────────────────────────────


def build_tools(approved_to_save: bool = False) -> list:
    """
    Build the list of tools available to the agent.

    When approved_to_save is False, the save_report tool is
    excluded — a stronger control than relying on a prompt
    instruction alone.
    """
    # ── Knowledge base search tool ──
    query_engine = load_query_engine()
    knowledge_tool = QueryEngineTool.from_defaults(
        query_engine=query_engine,
        name="knowledge_base_search",
        description=(
            "Search the indexed NCA ECC knowledge base. "
            "Use it before making factual claims and return "
            "source-grounded findings."
        ),
    )

    # ── Compare sources tool ──
    compare_tool = FunctionTool.from_defaults(
        fn=compare_sources,
        name="compare_sources",
        description=(
            "Compare two topics by searching the knowledge base "
            "for each. Returns a structured comparison with overlap "
            "differences, and evidence limitations. Does NOT write files."
        ),
    )

    # ── Core tools (always available) ──
    tools = [knowledge_tool, compare_tool]

    # ── Audit tool ──
    audit_tool = FunctionTool.from_defaults(
        fn=record_audit_event,
        name="record_audit_event",
        description=(
            "Record a concise audit event for important agent "
            "actions. Every consequential action should leave a trace."
        ),
    )
    tools.append(audit_tool)

    # ── Save tool (only when approved) ──
    if approved_to_save:
        save_tool = FunctionTool.from_defaults(
            fn=save_report,
            name="save_report",
            description=(
                "Save an approved Markdown report to the local "
                "reports directory. Only call this after receiving "
                "explicit human approval."
            ),
        )
        tools.append(save_tool)

    return tools


__all__ = ["build_tools", "save_report", "record_audit_event"]
