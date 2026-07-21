# Retrieval Evaluation Methodology

## Why Evaluate Retrieval?

Retrieval quality directly impacts the quality of agent responses. Poor retrieval causes hallucinations, incomplete answers, and reduced user trust. Evaluation must be systematic and data-driven.

## Core Retrieval Metrics

### Hit Rate@k
The percentage of queries where at least one expected source document appears in the top-k retrieved results. A high hit rate indicates the embedding model and chunking strategy are effectively capturing relevant content.

Formula: `HitRate@k = (Number of queries with expected source in top-k) / (Total queries)`

### Mean Reciprocal Rank (MRR)
The average of reciprocal ranks of the first relevant result. MRR rewards systems that place the correct source early in the ranking.

### Context Relevance
A human-rating or LLM-as-judge assessment of how much of the retrieved context directly supports the question. Irrelevant chunks in the context window waste tokens and can mislead the agent.

## Chunking Strategy Experiments

Chunk size is one of the most impactful parameters for retrieval quality.

| Chunk Size | Overlap | Expected Behaviour |
|---|---|---|
| 350 | 50 | Higher precision, may lose context |
| 700 | 100 | Balanced precision and context |
| 1200 | 150 | Better context completeness, may include noise |

### Experiment Protocol
1. Create three index variants with different chunk parameters
2. Prepare a test set of 10-25 questions with known source documents
3. Query each variant with the same questions
4. Compare Hit Rate and Context Relevance scores
5. Select the configuration with the best balance for your domain

## Evaluating Agent Tool Selection

Beyond retrieval quality, agent evaluation must measure whether the correct tools are selected:

- **Tool Selection Accuracy**: Did the agent choose the expected tool for the task?
- **Tool Misuse Rate**: How often did the agent call an inappropriate tool?
- **Loop Rate**: Percentage of runs that repeat tools without meaningful progress

## Evaluation Dataset Structure

Each record in an evaluation dataset should contain:
- Unique question ID
- Question text
- Expected source document(s)
- Expected tool(s) to use
- Prohibited tools
- Grading notes

## Failure Modes in Retrieval

1. **Semantic mismatch**: Query and document use different terminology
2. **Chunk boundary**: Information split across chunks reduces retrievability
3. **Metadata poor**: Missing file_name or source_type reduces traceability
4. **Overfitting to common terms**: High-frequency terms dominate relevance scores
5. **Context dilution**: Large chunks include irrelevant content that obscures the target
