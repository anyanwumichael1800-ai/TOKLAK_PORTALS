# Testing

```bash
python manage.py test tests            # SQLite (default)
DATABASE_URL=postgres://... python manage.py test tests   # Postgres (same engine as Supabase)
```

**Last run (Sprint 1): 54 tests, all passing on SQLite and on PostgreSQL 16.**

| Suite | What it proves |
|---|---|
| ProvisioningTests | New school gets per-school roles + protected Head Admin; one head per school enforced by DB |
| RemovalRuleTests | Head can't be removed; only Head manages Admins; teachers can't manage; removed members lose access |
| JoiningTests | Teacher code / admin link / invitations work, rotate, expire, are email-bound and single-use; failed joins create no account |
| TenantIsolationTests | Session tampering, cross-school ids, school switching, suspension |
| PermissionTests | Pages and navigation follow role permissions; unbuilt modules have no action buttons |
| AuditTests | Actions audited; entries immutable; secrets redacted |
| AuthTests | Throttling, login, open-redirect protection, POST-only logout |
| PasswordResetTests | Full reset flow through the Resend backend; unknown emails reveal nothing; works with email unconfigured |
| PlatformConsoleTests | Only platform admins enter; suspension audited |
| HealthTests | `/healthz`; integration registry never returns secret values |

Manual browser walkthrough (Playwright, desktop + 390px mobile): register school → dashboard → join codes → every settings page → invite parent → teacher joins with code (sees filtered menu, gets 403 on members) → admin joins via link on mobile. No console errors.

Rule: every new module adds tests for its tenant isolation and permission checks before it can be marked TESTED.
