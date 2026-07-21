"""
EvidenceOps Agent - Unit and Integration Tests

Tests cover configuration validation, tool behaviour, agent
orchestration, and API endpoints.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.config import config
from app.tools.research_tools import (
    compare_sources,
    record_audit_event,
    save_report,
)


# ── Fixtures ──


@pytest.fixture
def temp_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Isolate file operations to a temporary directory."""
    reports_dir = tmp_path / "reports"
    monkeypatch.setattr(config, "reports_dir", str(reports_dir))
    return reports_dir


# ── Configuration Tests ──


def test_config_has_groq_key() -> None:
    """Verify the Groq API key is configured."""
    assert config.groq_api_key, "GROQ_API_KEY must be set"
    assert config.groq_api_key.startswith("gsk_"), (
        "GROQ_API_KEY should start with 'gsk_'"
    )


def test_config_defaults() -> None:
    """Verify sensible default values."""
    assert config.top_k >= 1
    assert 0 < config.chunk_size <= 2000
    assert config.chunk_overlap < config.chunk_size
    assert config.max_tool_calls >= 1


# ── Tool Tests ──


class TestSaveReport:
    def test_creates_markdown_file(self, temp_dir: Path) -> None:
        message = save_report("Test Report", "# Result")
        assert "saved" in message.lower()
        assert (temp_dir / "test_report.md").exists()
        content = (temp_dir / "test_report.md").read_text()
        assert content == "# Result"

    def test_sanitises_filename(self, temp_dir: Path) -> None:
        save_report("../malicious/title with spaces!", "content")
        # The filename should be sanitised and stay inside reports/
        files = list(temp_dir.glob("*.md"))
        assert len(files) == 1
        assert ".." not in files[0].name

    def test_rejects_empty_title(self, temp_dir: Path) -> None:
        save_report("", "content")
        assert (temp_dir / "report.md").exists()


class TestRecordAuditEvent:
    def test_creates_jsonl(self, temp_dir: Path) -> None:
        record_audit_event("test", "tool executed")
        log_path = temp_dir / "audit_log.jsonl"
        assert log_path.exists()
        lines = log_path.read_text().strip().split("\n")
        assert len(lines) == 1
        event = json.loads(lines[0])
        assert event["action"] == "test"
        assert event["detail"] == "tool executed"
        assert "timestamp" in event

    def test_appends_to_existing_log(self, temp_dir: Path) -> None:
        record_audit_event("first", "event one")
        record_audit_event("second", "event two")
        log_path = temp_dir / "audit_log.jsonl"
        lines = log_path.read_text().strip().split("\n")
        assert len(lines) == 2


class TestCompareSources:
    def test_returns_json_string(self) -> None:
        # This tests the structure — actual retrieval requires index
        result = compare_sources(
            "governance controls", "access control", max_sources=2
        )
        data = json.loads(result)
        assert "topic_a" in data
        assert "topic_b" in data
        assert data["topic_a"]["query"] == "governance controls"
        assert data["topic_b"]["query"] == "access control"


# ── Integration Tests ──


@pytest.mark.asyncio
async def test_run_research_rejects_short_question() -> None:
    from app.orchestrator import run_research

    result = await run_research("Hi")
    assert "ERROR" in result


@pytest.mark.asyncio
async def test_run_research_rejects_empty() -> None:
    from app.orchestrator import run_research

    result = await run_research("   ")
    assert "ERROR" in result
