# Solix Finance AI — Finance Agent Rollout

## Guiding rule

Agents coordinate work and explain results; the deterministic finance engine
calculates; validation verifies; the authorized human approves judgment-heavy
or write actions. An LLM must never be the source of truth for balances, tax
amounts, reconciliations, payment status, or posted accounting records.

## Initial foundation

- A typed, explicit agent registry with stable IDs, purpose, status, data-access
  boundaries, action allowlists, and approval requirements.
- A permission-gated catalog endpoint: `GET /api/agents/catalog?org_id=<uuid>`.
- Catalog response is metadata only; no organization financial records are
  returned and planned agents are clearly marked as non-executable.
- Unknown agent IDs fail closed.

## Proposed delivery order

1. Finance Copilot: harden the existing read-only copilot tool-use path, add
   bounded tool loops, prompt-injection isolation, tenant-scoped query checks,
   and traceable tool/result metadata.
2. Invoice & Accounting Agent: reuse invoice OCR, validate extracted fields,
   suggest chart-of-account mappings, and create review-only drafts. Never post
   a journal entry automatically.
3. Bank Reconciliation Agent: reuse deterministic matching engine; produce
   match candidates and exceptions, with accountant approval before commit.
4. GST & TDS Review Agent: deterministic validation and reconciliation only;
   generate review packs, never file returns or make unsupported legal claims.
5. Financial Analyst Agent: use existing statement/variance/forecast engines;
   disclose method, data coverage, assumptions, and limitations.
6. Orchestrator: route requests to allowlisted agents, cap steps/tokens/time,
   persist audit events, require explicit approval for mutations, and support
   retries/idempotency without duplicate financial actions.

## Non-negotiable controls

- Every execution request is authenticated and authorized for the selected org.
- Data retrieval filters by organization in the database query itself.
- No cross-tenant context, memory, cache keys, or tool results.
- Structured inputs are validated before execution; tool names and arguments
  are allowlisted; outputs are schema-checked and grounded in tool results.
- Read-only by default. Mutations are drafts until explicit user approval.
- Agent actions are auditable; include actor, org, agent, tool, result status,
  approval state, and safe before/after references. Never log secrets or full
  sensitive invoice/bank payloads unnecessarily.
- Rate, concurrency, request-size, token, and maximum-step limits.
- LLM provider failures do not silently fall back to fabricated results.
- Feature flags and tests precede any production rollout.

## Current honest status

The registry and permission-gated catalog are a foundation, not a multi-agent
runtime. Only the existing Finance Copilot is an implemented AI workflow.
Invoice OCR and deterministic reconciliation already exist elsewhere in Solix
but are not yet coordinated through agent executors. Planned agents are
explicitly labeled as planned until their execution path and tests are shipped.
