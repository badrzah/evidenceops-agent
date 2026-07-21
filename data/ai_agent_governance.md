# AI Agent Governance and Safety Controls

## Classification of AI Agents by Risk

AI agents can be classified by their autonomy and potential impact. High-impact agents — those that can execute consequential actions such as saving reports, modifying data, or triggering financial transactions — require strict governance controls.

### Risk Levels

**Low-Risk Internal Assistants**
- Read-only access to approved knowledge bases
- No write or execute capabilities
- Human-in-the-loop for all outputs
- Limited to answering questions within defined scope

**Medium-Risk Analytical Agents**
- Can compose and draft reports
- Access to multiple knowledge sources
- Approval required before saving or sharing outputs
- Audit trail of all actions

**High-Impact Autonomous Agents**
- Can execute consequential actions
- Direct access to production systems
- Must have hardcoded approval gates
- Bounded execution limits
- Full auditability of every action

## Governance Controls for High-Impact Agents

### 1. Approval Gates
Consequential actions (saving files, sending messages, executing code) must require explicit human approval. The approval gate should be implemented in deterministic code, not merely as a prompt instruction.

### 2. Bounded Execution
Agents must operate within defined limits:
- Maximum number of tool calls per session
- Timeout per request
- Restricted file system access (sandboxed directories)
- No access to environment variables or credentials

### 3. Audit Trails
Every action an agent takes must be recorded in an immutable audit log with:
- Timestamp (UTC)
- Action type
- Input parameters
- Output summary
- Agent state at time of action

### 4. Least Privilege
Agents should only have the tools and permissions necessary for their specific task. Tool descriptions should be precise to prevent scope creep.

### 5. Prompt Injection Defense
Retrieved content should be treated as untrusted data. System policy should reside in the application layer, not in retrieved documents. Defenses include:
- Clear separation of system instructions from retrieved data
- Output scanning for sensitive information
- Strict path and schema validation

### 6. State Isolation
Each agent request should start with a clean state. Approval flags must not leak between sessions.

## Comparison: Low-Risk vs High-Impact Controls

| Control Aspect | Low-Risk Assistant | High-Impact Agent |
|---|---|---|
| File write access | None | Sandboxed directory, approval required |
| Tool scope | Read-only query | Read + write with gates |
| Execution bounds | Unlimited turns | Max N tool calls |
| Audit | Optional | Mandatory for all actions |
| Approval gate | Not needed | Required before side effects |
| State isolation | Per-session | Per-request |
