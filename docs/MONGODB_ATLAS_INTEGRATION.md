# MongoDB Atlas integration foundation

## Architecture boundary

- PostgreSQL remains the source of truth for the general ledger, journal entries, balances, tax calculations and accounting reports.
- MongoDB Atlas is an optional document/workflow store for flexible invoice-extraction payloads, AI run metadata, workflow state and operational audit events.
- FastAPI owns authorization, validation and writes to both stores. Never connect to Atlas directly from browser code.
- Do not duplicate financial balances or posted journal entries in MongoDB.

## Configuration

Set these backend environment variables in the deployment secret manager:

- `MONGODB_URI`: Atlas connection string (secret; never commit it).
- `MONGODB_DATABASE`: application database name (default: `solix_finance_ai`).
- `MONGODB_SERVER_SELECTION_TIMEOUT_MS`: bounded connection timeout (default: 3000).

An empty `MONGODB_URI` disables the integration and does not affect existing PostgreSQL-backed functionality. The client is lazy and does not connect during application import.

## First intended collections (not created by this foundation)

1. `invoice_extractions`: tenant-scoped OCR output, source-document reference, extractor version, validation status and timestamps. Store file bytes in controlled object storage, not as unbounded MongoDB documents.
2. `ai_runs`: tenant-scoped agent/task metadata, model identifier, input/output references, status, token/cost metadata and timestamps. Avoid storing secrets or unnecessary personal data.
3. `workflow_events`: tenant-scoped workflow transitions with actor, event type, entity reference and timestamp. Enforce append-only access at the application/database permission layer.

## Mandatory controls before using collections

- Derive `org_id` from the authenticated server-side identity; never trust a tenant ID supplied only by the client.
- Include `org_id` in every tenant-owned document and every query filter.
- Add schema validation and indexes, including tenant + created-at indexes, before production use.
- Use least-privilege Atlas database users and restrict Network Access to the backend's known egress path.
- Apply retention/deletion policies and redact credentials, bank account details and unnecessary personal data from AI traces.
- Add tests proving cross-tenant reads and writes are denied.
- Do not write a MongoDB document and a PostgreSQL ledger transaction as if they were one atomic transaction. Use explicit workflow states, idempotency keys and reconciliation for cross-store operations.

## Current scope

This change adds optional connection configuration and a lazy PyMongo client only. It does not create collections, move data, change ledger behavior, connect production credentials, or alter deployment settings. The next PR should add one narrowly scoped tenant-authorized workflow (recommended: invoice OCR extraction metadata) with indexes, validation and cross-tenant tests.
