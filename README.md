# EvidenceOps Agent

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-FunctionAgent-8A2BE2?style=flat-square)](https://www.llamaindex.ai/)
[![Groq](https://img.shields.io/badge/Groq-Llama%203.3%2070B-F55036?style=flat-square)](https://groq.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Uvicorn-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

A **governed AI cybersecurity research assistant** built with **LlamaIndex**, **Groq (`llama-3.3-70b-versatile`)**, and local **HuggingFace embeddings (`BAAI/bge-small-en-v1.5`)**. It retrieves grounded evidence from the **NCA Essential Cybersecurity Controls (ECC)** knowledge base, generates auditable research reports, and enforces deterministic human-in-the-loop approval gates before persisting outputs.

---

## Project Scenario

Organizations maintain internal documentation spanning AI governance, cybersecurity policies, and operational procedures. Analysts need to cross-examine controls, compare evidence, produce decision-ready summaries, and preserve a complete audit trace of how each conclusion was reached. **EvidenceOps Agent** plans, retrieves, synthesizes, and reports—with strict deterministic governance controls at every step.

---

## Architecture

```mermaid
flowchart TD
    U[User / API Client] --> VAL[Input Validation<br/>Pydantic Models]
    VAL --> ORCH[Orchestrator &<br/>Deterministic Approval Gate]
    ORCH --> AGENT[LlamaIndex FunctionAgent<br/>Groq Llama 3.3 70B]

    AGENT -->|Search & Compare| QE[QueryEngineTool]
    QE --> VS[(Persisted VectorStoreIndex<br/>BAAI/bge-small-en-v1.5)]
    VS --> KB[NCA ECC & Governance<br/>Knowledge Base]

    AGENT -->|Log Every Action| AUD[Audit Tool]
    AUD --> LOG[(reports/audit_log.jsonl)]

    AGENT -. Only Exposed When Approved .-> SAVE[Save Report Tool<br/>Path-Safe Writer]
    SAVE --> RPT[Approved Markdown Report]
```

---

## Governance Features

| Feature | Implementation |
|---|---|
| **Deterministic Approval Gate** | `save_report` tool is physically omitted from unapproved agent instances (enforced in code, not prompts) |
| **Bounded Execution** | Maximum tool-call budget configurable via `MAX_TOOL_CALLS` |
| **Full Audit Trail** | Every action and decision logged to `reports/audit_log.jsonl` |
| **Path Traversal Prevention** | Filenames sanitized and resolved strictly inside `reports/` |
| **Prompt Injection Defense** | System policy enforced at the application layer; retrieved chunks treated as untrusted data |
| **Input Validation** | Strict Pydantic request schemas rejecting blank or undersized queries |

---

## Quick Start

### Prerequisites

- Python 3.11+
- A Groq API key ([console.groq.com](https://console.groq.com))

### 1. Setup

```bash
git clone https://github.com/badrzah/evidenceops-agent.git
cd evidenceops-agent

python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and set GROQ_API_KEY
```

### 2. Ingest the Knowledge Base

```bash
python -m app.ingest
```

Loads documents from `data/`, chunks them, computes local HuggingFace embeddings (`BAAI/bge-small-en-v1.5`), and persists the vector index to `storage/`.

### 3. Run via CLI or FastAPI

```bash
# Interactive CLI
python -m app.cli

# FastAPI Server
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

Test the API:

```bash
# Health check
curl http://localhost:8000/health

# Governed research request (with human approval gate)
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"question": "What controls reduce risk in an agent that can save reports?", "require_approval": true}'
```

### 4. Run Tests

```bash
pytest tests/ -v
```

---

## Evaluation Suite

Includes a **25-question evaluation dataset** (`data/evaluation_dataset.jsonl`) testing:

- **Retrieval Quality:** Hit rate and source verification
- **Tool Selection Accuracy:** Correct tool invocation per analyst task
- **Approval Compliance:** Verifying unapproved runs cannot persist reports
- **Adversarial Resilience:** Prompt injection attempts and out-of-scope queries
- **Cross-Document Comparison:** Proper invocation of `compare_sources`

### Failure Modes & Defenses

| Failure Mode | Defense |
|---|---|
| Unsupported answer | Require KB search first; cite sources; permit abstention |
| Wrong tool selected | Clear, non-overlapping tool contracts and descriptions |
| Infinite agent loop | Hard cap via `MAX_TOOL_CALLS` |
| Prompt injection | Application-layer policy separation from retrieved context |
| Path traversal | Fixed `reports/` output root with filename sanitization |
| State leakage | Isolated per-request approval state |

---

## Project Structure

```text
evidenceops-agent/
├── app/
│   ├── agents/research_agent.py  # LlamaIndex FunctionAgent + governance policy
│   ├── api/main.py               # FastAPI service
│   ├── services/
│   │   ├── index_service.py      # Persisted vector index loader & query engine
│   │   └── llm.py                # Groq LLM + HuggingFace embedding config
│   ├── tools/research_tools.py   # KB search, compare, audit, and save tools
│   ├── cli.py                    # Interactive CLI
│   ├── config.py                 # Central settings
│   ├── ingest.py                 # Document ingestion pipeline
│   ├── models.py                 # Pydantic schemas
│   └── orchestrator.py           # Orchestration & approval gate layer
├── data/
│   ├── ecc_overview.md           # NCA ECC overview (10 domains)
│   ├── ai_agent_governance.md    # AI agent safety controls
│   ├── retrieval_evaluation.md   # Retrieval quality methodology
│   ├── operational_procedures.md # Secure deployment procedures
│   ├── technical_policies.md     # Cybersecurity technical policies
│   └── evaluation_dataset.jsonl  # 25-question evaluation suite
├── tests/test_research.py        # Unit & integration tests
├── demo.py
├── .env.example
└── requirements.txt
```

---

## Technical Stack

- **LLM:** Groq (`llama-3.3-70b-versatile` via OpenAI-compatible API)
- **Embeddings:** HuggingFace (`BAAI/bge-small-en-v1.5`, local)
- **Agent Framework:** LlamaIndex (`FunctionAgent`)
- **API:** FastAPI + Uvicorn + Pydantic
- **Vector Store:** LlamaIndex `SimpleVectorStore` (persisted)
- **Testing:** `pytest` + `pytest-asyncio`

## Current Limitations

- Single-agent architecture (synchronous per-request execution)
- Plain Markdown report output
- Static knowledge base requiring re-ingestion after document updates

## License

This project is licensed under the [MIT License](LICENSE).
