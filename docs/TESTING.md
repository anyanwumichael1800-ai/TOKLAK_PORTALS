# Testing

```bash
python manage.py test tests            # SQLite (default)
DATABASE_URL=postgres://... python manage.py test tests   # Postgres (same engine as Supabase)
```

**Last run (Sprint 2): 95 tests, all passing on SQLite and on PostgreSQL 16.** Upgrade path also exercised: a Phase A Postgres database was migrated forward and `sync_permissions` added 9 grants, then 0 on re-run.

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

### Phase B suites (`tests/test_phase_b.py`)
| Suite | What it proves |
|---|---|
| RegistrationTests | Admission numbers sequential/unique/per-school; sibling reuse by phone formats; teacher view-only; no guardian contacts for teachers; cross-school 404 |
| AdmissionsTests | Accept creates student + link, never verifies; no double-accept; sibling application reuses guardian; reject |
| GuardianAccessTests | Unverified sees nothing; only linked children; switching; session tampering; custody restriction; ended links; aspect flags; cross-school isolation for the same login; staff pages blocked |
| InvitationLinkingTests | Guardian/student invites link records; teacher-parent keeps role; old invites revoked; cross-school refused |
| StaffFamilyLinkWebTests | Verification permission + method rules; cross-school ids 404; forms reject other schools' guardians; all pages render |
| RoleUpgradeTests | New permissions reach existing schools without undoing custom changes |

Browser walkthrough (Sprint 2): register 3 students (one sibling via +234 phone format) → admissions application → verify and invite guardian → parent accepts on a 390px phone, switches children, is refused the staff directory → staff adds custody restriction → child disappears from the parent's portal.

Rule: every new module adds tests for its tenant isolation and permission checks before it can be marked TESTED.
