# Operational Procedures for Secure Agent Deployment

## Pre-Deployment Checklist

Before deploying an AI agent to production, the following checks must be completed:

### Security Review
- [ ] All tools have explicit scope limitations
- [ ] No tool can access environment variables or credentials
- [ ] File system access is restricted to a sandboxed directory
- [ ] Path traversal attacks are prevented by input sanitisation
- [ ] All consequential actions require human approval
- [ ] Approval gates are implemented in deterministic code, not prompts

### Audit Readiness
- [ ] Every tool call is logged with timestamp and parameters
- [ ] Audit logs are append-only and tamper-evident
- [ ] Log retention period is defined
- [ ] Audit events are correlated with request IDs

### Performance Baselines
- [ ] Latency is measured for a standard query
- [ ] Token usage per query is tracked
- [ ] Tool call counts are bounded
- [ ] Timeout limits are configured

### Testing
- [ ] Unit tests pass for all deterministic components
- [ ] Integration tests verify tool selection accuracy
- [ ] Adversarial tests confirm prompt injection resistance
- [ ] Evaluation dataset queries produce expected results

## Incident Response for Agent Systems

When an agent behaves unexpectedly:

1. **Isolate**: Disable the agent's write/execute capabilities
2. **Analyse**: Review audit logs for the unexpected behaviour
3. **Identify root cause**: Determine if it's a retrieval issue, tool misconfiguration, or prompt vulnerability
4. **Apply fix**: Update system prompt, tool descriptions, or add validation
5. **Verify**: Re-run the failing query against the evaluation dataset
6. **Document**: Record the incident, root cause, and remediation

## Configuration Management

All agent configurations (system prompts, tool definitions, model parameters) should be version-controlled. Changes should follow a review process:

1. Propose change with rationale
2. Test against evaluation dataset
3. Review for security implications
4. Approve and merge
5. Monitor post-deployment metrics

## Monitoring and Observability

Key metrics to monitor in production:
- Average latency per request
- Token consumption per session
- Tool selection distribution
- Approval request rate and acceptance ratio
- Error rate (tool failures, timeouts)
- User satisfaction (approval/rejection ratio)
