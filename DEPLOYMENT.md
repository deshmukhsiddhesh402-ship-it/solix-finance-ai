# Deployment and Publish Readiness

This guide is a release checklist, not a claim that the current repository is production-ready. Solix contains working foundations and several finance modules, but known integration and operational gaps remain. Do not deploy real customer financial data until the release gates below are satisfied.

## Architecture

- **Web frontend:** Next.js App Router, React, and TypeScript. Deploy the `frontend/` directory to Vercel (or run its Dockerfile).
- **API backend:** FastAPI. Deploy `backend/Dockerfile` to a Python/container host.
- **Database:** PostgreSQL with the pgvector extension. PostgreSQL remains the source of truth for accounting records.
- **Cache:** Redis.
- The frontend server-side routes call the API using `BACKEND_URL`. This is a server-only variable; do not expose it with a `NEXT_PUBLIC_` prefix.

## 1. Required production configuration

Set values in the hosting provider's encrypted environment-variable settings. Never commit real credentials or paste them into GitHub issues or pull requests.

### Frontend (Vercel)

| Variable | Required | Purpose |
| --- | --- | --- |
| `BACKEND_URL` | Yes | HTTPS base URL of the deployed FastAPI service; used by NextAuth OTP verification and server-side API routes. |
| `NEXTAUTH_URL` | Yes | Canonical public HTTPS URL of the web app. |
| `NEXTAUTH_SECRET` | Yes | Long random secret used by NextAuth. |
| `GOOGLE_CLIENT_ID` | If Google sign-in is enabled | Google OAuth client ID. |
| `GOOGLE_CLIENT_SECRET` | If Google sign-in is enabled | Google OAuth client secret. |
| `MICROSOFT_CLIENT_ID` | If Microsoft sign-in is enabled | Microsoft Entra application client ID. |
| `MICROSOFT_CLIENT_SECRET` | If Microsoft sign-in is enabled | Microsoft Entra application client secret. |
| `MICROSOFT_TENANT_ID` | Optional | Microsoft tenant ID; the code defaults to `common`. |

Configure OAuth callback URLs to match the deployed frontend URL and the NextAuth callback path. Use HTTPS in production.

### Backend (FastAPI host)

| Variable | Required | Purpose |
| --- | --- | --- |
| `ENV` | Yes | Set to `production`. |
| `DATABASE_URL` | Yes | Managed PostgreSQL connection string with pgvector available. |
| `ALLOWED_ORIGINS` | Yes | Exact HTTPS frontend origin(s), comma-separated; never use `*` in production. |
| `JWT_SECRET` | Yes | Random secret of at least 32 characters; never use the development placeholder. |
| `REDIS_URL` | Recommended / feature-dependent | Redis connection string for cache and session-related services. |
| `ANTHROPIC_API_KEY` | AI features | Anthropic API credential for Claude-backed features. |
| `VOYAGE_API_KEY` | Optional | Enables embedding-based semantic retrieval where configured. |
| `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET` | Billing only | Razorpay credentials; use test mode first and configure the webhook URL in Razorpay. |

The backend validates the production environment, database URL, JWT secret, and CORS origins during startup. Add other settings only after confirming they are read by the application code.

## 2. Hosting setup

### Frontend

1. Connect the repository to the Vercel project only after the intended Git repository and team are confirmed.
2. Set the Vercel project Root Directory to `frontend`.
3. Use the Node.js version supported by the checked-in Next.js version and keep it aligned with CI. CI currently builds with Node 20; do not silently use a different major version without validating it.
4. Set the frontend variables above for Preview and Production separately. Use non-production credentials and data in Preview.
5. Confirm the Vercel deployment protection settings. SSO/password protection can prevent public visitors from opening the site; change protection only after the owner explicitly chooses public or private access.
6. Deploy a Preview first and verify authentication, API connectivity, dashboard, exports, and error handling.

### Backend, database, and cache

1. Deploy the backend using `backend/Dockerfile` on a host that supports persistent outbound connections and the required Python dependencies.
2. Provision PostgreSQL with pgvector and Redis. Use managed services or a secured private network; do not expose database/cache ports publicly.
3. Configure backend production variables and allow only the deployed frontend origin in CORS.
4. Back up the database before applying reviewed Alembic migrations. Do not apply schema changes automatically as part of a first production deploy.
5. Verify `/api/health` for liveness and `/api/ready` for database readiness.
6. Configure logs, alerts, backups, retention, and a recovery procedure before onboarding customers.

## 3. Release gates

Do not mark a release ready until all applicable items are complete:

- [ ] The dependency PR stack has been reviewed and integrated into `main` in dependency order. A passing CI run on a stacked feature branch does not prove that `main` is green.
- [ ] The latest `main` commit passes backend tests, frontend lint, and a production frontend build.
- [ ] Tenant isolation and RBAC are enforced on every financial-data read/write route, not only in the permission helper or selected newer routes.
- [ ] Database migrations are reviewed, tested against a backup/staging database, and have a rollback/recovery plan.
- [ ] In-memory chat and Excel Automation session state has been moved to durable storage before multi-instance or real-user traffic.
- [ ] Scheduled reports and notifications have a real worker/delivery provider or are disabled in the public product.
- [ ] Billing usage limits are enforced on every metered endpoint; Razorpay test-mode checkout and webhook handling are verified end-to-end before enabling live payments.
- [ ] OCR, AI, semantic search, exports, and database-backed dashboard workflows have been exercised against staging services, not only unit tests.
- [ ] Financial calculations, tax-year assumptions, and customer-facing disclaimers have been reviewed by qualified professionals before being used for filing or statutory decisions.
- [ ] Privacy policy, terms, data retention/deletion, support contact, incident response, and vulnerability-reporting process are published.
- [ ] Production secrets, OAuth callbacks, CORS, domain/SSL, monitoring, backups, and access protection are verified.

## 4. Smoke-test checklist

Run these against a staging environment with synthetic data:

1. Register/sign in using each enabled authentication provider; verify OTP expiry, replay rejection, and non-disclosure of OTPs outside development.
2. Create two organizations and confirm a user from one organization cannot read or mutate the other organization's records.
3. Post a balanced journal entry; verify trial balance, P&L, balance sheet, and dashboard totals.
4. Exercise GST/TDS calculators with documented boundary cases; verify the applicable financial-year assumptions.
5. Import a synthetic bank statement and verify reconciliation matches, ambiguous matches, and BRS totals.
6. Upload synthetic invoice/document files; verify size/type limits, OCR extraction, and safe error responses.
7. Verify Excel/PDF exports do not leak another tenant's records and neutralize spreadsheet formula injection.
8. Test AI provider failure, rate limits, upload limits, and missing optional credentials.
9. Verify audit records for financial mutations and ensure logs do not contain tokens, OTPs, or full sensitive financial documents.
10. Confirm backups can be restored and that health/readiness alerts work.

## 5. Current known release cautions

- A passing branch CI is not a substitute for a green `main` build and a reviewed merge of the full stacked PR dependency chain.
- The existing Vercel deployment may be older than the code being reviewed. Confirm the deployed commit before sharing it as the current product.
- Hosting environment variables, OAuth provider settings, API backend connectivity, and public/private deployment protection are environment-specific and must be configured by the owner.
- Several modules have explicitly documented gaps: RBAC coverage on older routers, in-memory session storage, background delivery for scheduled reports/notifications, metered billing enforcement, and live-provider/database end-to-end verification.

## 6. Production release procedure

1. Freeze the release candidate at a reviewed commit on `main`.
2. Confirm all required CI and security checks pass on that exact commit.
3. Deploy backend and database changes to staging first; verify migrations and smoke tests.
4. Deploy the frontend as a Vercel Preview and test against staging API/data.
5. Obtain owner approval for the exact production commit, production environment, domain/access policy, and any migration.
6. Stage production deployment, verify the staged build, then promote that tested build.
7. Monitor application errors, API readiness, database connectivity, billing webhooks, and authentication immediately after release.
8. Keep a tested rollback plan and do not load real customer data until the release gates are closed.
