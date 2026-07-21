# EvidenceOps Agent

A governed research assistant built with **LlamaIndex**, **Groq**, and **HuggingFace embeddings**. Retrieves evidence from the NCA Essential Cybersecurity Controls (ECC) knowledge base, produces auditable reports, and enforces human approval before saving outputs.

## Project Scenario

An organisation owns internal documents about AI governance, cybersecurity policies, and operational procedures. Analysts need to review documents, compare evidence, produce decision-ready summaries, and preserve a trace of how each conclusion was produced. EvidenceOps Agent is the solution: a governed research agent that plans, retrieves, synthesises, and reports — all with auditability and approval gates.

## Architecture

```
User / API Client
       |
       v
Input Validation (Pydantic)
       |
       v
LlamaIndex FunctionAgent
       |       |
       |       +--> Audit Tool --> JSONL audit log
       +-----------> Save Tool --> Approved Markdown report
       +-------------------> QueryEngineTool
                                   |
                                   v
                            VectorStoreIndex
                                   |
                                   v
                     NCA ECC Knowledge Base
```

## Quick Start

### Prerequisites

- Python 3.11+
- A Groq API key ([get one free](https://console.groq.com))

### Setup

```bash
# Clone or cd into the project
cd evidenceops-agent

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and set your GROQ_API_KEY
```

### Ingest the Knowledge Base

```bash
python -m app.ingest
```

This loads documents from `data/`, chunks them, creates embeddings with HuggingFace (`BAAI/bge-small-en-v1.5`), and persists the index to `storage/`.

### Run the CLI

```bash
python -m app.cli
```

### Run the API

```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

```bash
# Health check
curl http://localhost:8000/health

# Research request (requires approval)
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"question": "What controls reduce risk in an agent that can save reports?", "require_approval": true}'
```

### Run Tests

```bash
pytest tests/ -v
```

## Project Structure

```
evidenceops-agent/
├── app/
│   ├── agents/
│   │   └── research_agent.py    # LlamaIndex FunctionAgent + system prompt
│   ├── api/
│   │   └── main.py              # FastAPI service
│   ├── services/
│   │   ├── index_service.py     # Load/query persisted index
│   │   └── llm.py               # LLM + embedding model config
│   ├── tools/
│   │   └── research_tools.py    # Agent tools (KB search, audit, save, compare)
│   ├── cli.py                   # Interactive CLI
│   ├── config.py                # Central configuration
│   ├── ingest.py                # Ingestion pipeline
│   ├── models.py                # Pydantic request/response models
│   └── orchestrator.py          # Orchestration + approval layer
├── data/
│   ├── ecc_overview.md          # NCA ECC overview (10 domains)
│   ├── ai_agent_governance.md   # AI agent safety controls
│   ├── retrieval_evaluation.md  # Retrieval quality methodology
│   ├── operational_procedures.md# Secure deployment procedures
│   ├── technical_policies.md    # Cybersecurity technical policies
│   └── evaluation_dataset.jsonl # 25-question evaluation set
├── reports/                     # Saved reports and audit logs
├── storage/                     # Persisted vector index
├── tests/
│   └── test_research.py         # Unit + integration tests
├── .env.example
├── requirements.txt
└── README.md
```

## Governance Features

| Feature | Implementation |
|---|---|
| **Approval Gate** | `save_report` tool removed from unapproved agents (deterministic, not prompt-based) |
| **Bounded Execution** | Max tool calls configurable via `MAX_TOOL_CALLS` |
| **Audit Trail** | Every action logged to `reports/audit_log.jsonl` |
| **Path Traversal Prevention** | Filenames sanitised; resolved path checked against `reports/` |
| **Prompt Injection Defense** | System policy in application layer; retrieved content treated as untrusted data |
| **Input Validation** | Question length minimum; empty/blank rejection |

## Evaluation

The project includes a 25-question evaluation dataset (`data/evaluation_dataset.jsonl`) covering:

- **Retrieval quality**: hit rate, source verification
- **Tool selection accuracy**: correct tool chosen for task
- **Approval compliance**: agent cannot save before approval
- **Adversarial cases**: prompt injection, missing topics
- **Comparison tasks**: proper use of compare_sources

## Failure Modes and Defenses

| Failure Mode | Defense |
|---|---|
| Unsupported answer | Require KB search first; expose sources; allow abstention |
| Wrong tool selected | Clear tool names/descriptions; non-overlapping capabilities |
| Infinite loop | Bounded execution (max tool calls) |
| Prompt injection | Policy in application layer, not in retrieved data |
| Path traversal | Fixed output directory; sanitized filenames |
| State leakage | Per-request approval state; no cross-session leaking |

## Technical Stack

- **LLM**: Groq (`llama-3.3-70b-versatile` via OpenAI-compatible API)
- **Embeddings**: HuggingFace (`BAAI/bge-small-en-v1.5`, local)
- **Framework**: LlamaIndex (`FunctionAgent`)
- **API**: FastAPI + Uvicorn
- **Storage**: LlamaIndex SimpleVectorStore (persisted)
- **Testing**: pytest + pytest-asyncio

## Limitations

- Single-agent architecture (no multi-agent coordination — see Advanced Extension in the guide)
- Synchronous execution per request
- Reports are plain Markdown (no rich formatting)
- Knowledge base is static; re-ingestion required for new documents
