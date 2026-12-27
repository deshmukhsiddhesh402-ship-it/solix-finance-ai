# Solix Finance AI — CTO Repository Audit

**Audit date:** 2026-12-27  
**Repository:** https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai  
**Audited base:** main at 975a31c5afbfca43ee8452e8a29995aad4c2b653  
**Scope:** Public GitHub repository metadata, main-branch tree and files, open pull-request metadata/diffs, GitHub Actions run summaries and selected failed-job logs.  
**Limitations:** No local checkout, application execution, live database, secrets, OAuth provider, email/SMS provider, or production deployment was accessed. This is a repository and CI audit, not a penetration test or accounting certification.

## Executive summary

Solix has a substantial existing codebase and many useful feature branches. The immediate risk is not a lack of AI features; it is integration discipline: main is behind active branches, the PR queue is very large, main has no required branch protection checks, and some security/feature PRs fail because the accounting asset lifecycle code expected by tests is not present on main.

The December 24 frontend compatibility stack (PRs #341–#345) reaches a green CI result on PR #345. That is encouraging, but the chain is still draft and has not been merged. Other direct-to-main PRs (#336, #339 and #340) have failing backend tests and should not be merged as-is.

**Recommendation:** Stabilise and integrate existing work before adding new LLM/RAG features. Keep PostgreSQL as the accounting system of record. Do not deploy with customer financial data until security, migration, tenant-isolation, operational and end-to-end release gates have been verified.

## 1. Main branch and repository state

- Default branch: main.
- Main HEAD at audit time: 975a31c5afbfca43ee8452e8a29995aad4c2b653; the latest commit shown on main is dated 2026-11-28.
- The repository reports later pushes on 2026-12-24, but those changes are on feature/PR branches, not main.
- The recursive main tree contains 215 entries and 13 Python backend test files.
- Main currently pins Next.js 14.2.15, React 18.3.1 and Recharts 2.12.7 in frontend/package.json.
- Main contains backend/.env.example and frontend/.env.local.example. The four production-named environment files described in an older audit are not present in the current main tree. This does not prove that no credentials were ever present in earlier Git history; credential-history review and rotation decisions must be handled separately.
- The current tree contains database/schema.sql and three numbered SQL migration files: 003_tax_transaction_tagging.sql, 011_inventory_item_active_status.sql and 013_fixed_asset_active_status.sql. The numbering gaps are not proof of missing migrations, but the project needs a documented, reproducible migration/bootstrap strategy and an applied-schema verification process.

## 2. Critical repository governance finding

**Main branch protection is disabled.** GitHub reports main as unprotected, with required status-check enforcement off and no required checks configured.

This means the repository does not currently enforce a green CI result before a change reaches main. Enable branch protection or a ruleset requiring the agreed CI checks and review before merging. Do not enable it blindly until the canonical checks have been consolidated and verified.

## 3. Pull-request backlog and dependency review

The open-PR listing returned the first 100 records for the repository. Therefore, there are at least 100 open PRs; the exact total requires pagination. Most recent entries are drafts, and many are narrow validation, security, accounting, banking or test changes. This backlog needs triage rather than more parallel feature branches.

### December 24 stacked frontend/documentation chain

The dependency order is:

1. PR #341 — fixed-asset route params compatibility; base: security/next15-react19-upgrade.
2. PR #342 — inventory route params compatibility; base: PR #341 branch.
3. PR #343 — Recharts v3 dashboard tooltip compatibility; base: PR #342 branch.
4. PR #344 — README stack and product-scope correction; base: PR #343 branch.
5. PR #345 — deployment and production-readiness guide; base: PR #344 branch.

The individual earlier snapshots failed for expected downstream incompatibilities:
- PR #341 CI failed because inventory route handlers still accessed asynchronous route params synchronously. PR #342 addresses that route change.
- PR #342 CI failed because the dashboard tooltip formatter still used an incompatible Recharts callback type. PR #343 addresses that type issue.
- PRs #343, #344 and #345 each have successful Solix CI runs. PR #345's run completed both frontend and backend jobs successfully: backend dependency installation + pytest, and frontend install + lint + production build.

This supports reviewing the chain in dependency order. It does not authorise automatic merging: confirm the current head SHAs, final CI, review feedback and target base immediately before each merge.

### Direct-to-main PRs with backend failures

- PR #336 — fail-closed runtime environment and OTP response changes. Its backend CI run reports 22 failures and 200 passes.
- PR #339 — approval-gated Gemini coding-agent foundation. Its backend CI run reports 22 failures and 182 passes.
- PR #340 — optional MongoDB Atlas foundation. Its backend CI run reports 22 failures and 187 passes; frontend CI passed.

The failed tests repeatedly import missing FixedAsset / InventoryItem models and fixed-asset/inventory archive, audit-history and depreciation-preview handlers from the main-branch accounting modules. These are not failures that should be hidden by skipping tests. The correct next step is to reconcile the feature branches that implement those contracts, make the test and implementation history coherent, and rerun the full suite on a clean integration branch.

PR #340's architectural boundary is appropriate in principle: MongoDB is optional and PostgreSQL remains authoritative for journals and balances. However, adding a database client dependency does not itself prove an end-to-end feature. Keep the PR isolated until the backend baseline is green and connection lifecycle, tenant metadata, failure behavior and tests are reviewed.

## 4. CI workflow findings

**Main's latest observed CI run is failing.** Push run 46151965610 on main commit 975a31c5 (2026-11-28) completed with failure: the backend test job failed, frontend lint/build passed, and the Docker backend build/deploy jobs were skipped. The backend summary was 22 failed and 182 passed, with failures in fixed-asset and inventory lifecycle imports. Treat this as the current main baseline until a newer main-branch run proves otherwise.

Main contains two workflows:

- .github/workflows/ci.yml — backend pytest and frontend lint/build on pull requests, plus pushes to main/security branches.
- .github/workflows/ci-cd.yml — backend and frontend tests, Docker image build/push on qualifying main/develop pushes, and an optional deployment-webhook step.

Findings:

1. The two workflows duplicate parts of the test pipeline and have different trigger conditions. Establish one canonical required validation workflow or clearly separate CI from release/publish workflows.
2. Main has no committed frontend/package-lock.json. Both workflows use npm install, which can resolve changing transitive dependency versions. Commit the lockfile and use npm ci.
3. The CI/CD workflow's tracked-environment-file guard appears incorrectly escaped:

~~~bash
grep -E '(^|/)\\.env($|\\.)'
~~~

A shell check against literal paths such as backend/.env and backend/.env.example returned no matches for that expression. The guard therefore does not reliably detect .env files. Correct the expression and add a small regression test using representative paths. The current main tree only contains example files, but the guard must work before relying on it.
4. The latest green PR #345 run is a Solix CI run, not proof that Docker image publishing or the optional deployment webhook works. No production deployment was performed or verified.
5. The current main commit has no required checks configured at branch level. Fix workflow correctness first, then require the canonical checks.

## 5. Product and documentation accuracy

The current main README is stale and overstates completion:
- It says all 10 planned modules are built and lists additional modules as complete.
- It claims a DEPLOYMENT.md guide exists, while the current main tree does not contain that file.
- It describes a Next.js 14 / React 18 / Recharts 2 stack, while the December 24 stacked branch documents Next.js 15.5.29 / React 19 / Recharts 3.

PR #344 corrects the scope and stack language. PR #345 adds DEPLOYMENT.md and explicitly describes it as a readiness checklist, not proof of production readiness. Keep those documentation corrections attached to the compatibility chain.

## 6. Security and accounting release gates

Before any public beta with real financial data, verify on an integration branch and then in staging:

- Authentication: no OTP disclosure outside explicitly isolated local development; rate limits, resend cooldown, durable shared storage and a configured delivery provider.
- Authorization: enforce RBAC and organization membership on every protected route, including dashboard, chat, OCR, banking, tax, billing, notifications and accounting.
- Tenant isolation: derive organization scope from authenticated membership, never trust a caller-supplied organization ID; add cross-tenant negative tests for reads and writes.
- Secrets: audit current files and Git history without printing secret values; rotate any credential that may have been exposed. Do not rewrite public history or force-push without a separate backup and explicit approval.
- Accounting: Decimal-safe amounts, balanced journal invariants, valid debit/credit lines, idempotent posting, reversals, period locks and auditable mutations.
- Database: validate schema.sql and every migration against a disposable PostgreSQL/pgvector instance; document upgrade and rollback behavior. Do not apply migrations to production as part of this audit.
- Audit log: verify tenant scoping, actor identity, completeness and tamper resistance.
- Operational state: move process-local OTP, OCR and Excel sessions to shared durable storage before multi-instance deployment; configure workers for scheduled jobs if those features are advertised.
- Tax: make statutory rules effective-date/FY aware and independently verify rates, thresholds and filing outputs before presenting them as filing-ready.

The older SECURITY_REPORT.md and PROJECT_AUDIT.md describe findings from earlier revisions. Treat them as historical evidence and revalidate each item against the current branch before calling it an active vulnerability.

## 7. Recommended execution order

### P0 — Repository safety and integration baseline
1. Fix and test the .env guard in CI/CD.
2. Add frontend lockfile and make installs reproducible.
3. Consolidate the duplicated CI responsibilities and verify both backend and frontend jobs on main-equivalent code.
4. Enable required status checks and review protection on main after the canonical workflow is reliable.
5. Triage the 100+ open PR backlog; identify stale, duplicate and stacked work.

### P1 — Integrate existing feature work
6. Review and integrate the #341 → #342 → #343 → #344 → #345 dependency chain in order, only after each head is current and green.
7. Reconcile the missing fixed-asset/inventory model and route contracts behind the failing #336/#339/#340 CI runs. Do not skip the failing tests.
8. Re-run the complete backend suite and frontend lint/build on the resulting integration branch.

### P2 — Security and accounting correctness
9. Complete route-by-route RBAC and tenant-isolation coverage.
10. Verify OTP, JWT, secrets, audit-log, migration and accounting invariants.
11. Perform staging integration tests with disposable data and no customer credentials.

### P3 — AI/RAG after the foundations are stable
12. Keep PostgreSQL as the accounting system of record and use pgvector for tenant-scoped retrieval.
13. Add a provider abstraction with a local/open-weight option where hardware permits; external APIs remain optional and may incur charges.
14. Ensure LLM output only explains or drafts. Deterministic Python engines calculate; validation checks; humans approve ledger postings and filings.
15. Add citations, tenant-scoped retrieval tests, prompt-injection defenses, usage metering and audit events before enabling customer-facing AI.

## 8. Evidence links

- Main branch: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/tree/main
- Main commit: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/commit/975a31c5afbfca43ee8452e8a29995aad4c2b653
- Open PRs: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pulls
- PR #341: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/341
- PR #342: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/342
- PR #343: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/343
- PR #344: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/344
- PR #345: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/345
- PR #336: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/336
- PR #339: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/339
- PR #340: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/pull/340
- PR #345 successful CI run: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/actions/runs/51597679684
- PR #340 failed CI run: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/actions/runs/49795268587
- PR #339 failed CI run: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/actions/runs/49564078517
- PR #336 failed CI run: https://github.com/deshmukhsiddhesh402-ship-it/solix-finance-ai/actions/runs/48970571990

## Audit conclusion

The codebase should be preserved. Do not start a replacement project, merge drafts indiscriminately, or add another parallel agent/LLM subsystem before stabilisation. The immediate development objective is a protected main branch, a reproducible green CI baseline, coherent asset/inventory accounting contracts, and verified tenant isolation. Only then should the team expand customer-facing RAG and AI-agent capabilities.

**No application code, production settings, database, secrets or main-branch files were changed during this audit.**