# Feature tracker

Statuses: NOT STARTED · PLANNED · IN PROGRESS · IMPLEMENTED · TESTED · VERIFIED · BLOCKED.
"TESTED" = automated tests pass. "VERIFIED" = tests pass **and** the flow was exercised end-to-end in a real browser against a running server.

## Phase A — Foundation (Sprint 1)

| Feature | Status | Evidence |
|---|---|---|
| Project architecture | VERIFIED | ARCHITECTURE.md; `manage.py check` clean; boots in production mode |
| Database (Postgres/Supabase-ready, migrations) | VERIFIED | Migrations + 54 tests pass on Postgres 16 and SQLite |
| Supabase Data API lock-down (RLS deny-all) | TESTED | `harden_supabase` run on Postgres 16; `anon` reads 0 rows |
| Authentication (email login, logout via POST) | VERIFIED | AuthTests; browser walkthrough |
| Login throttling (shared cache) | TESTED | `test_login_rate_limited` |
| Password reset (via Resend) | TESTED | PasswordResetTests (end-to-end with mocked delivery). Not yet tried with a live Resend key |
| Role-based authorization (DB permissions, per-school roles) | VERIFIED | PermissionTests; teacher menu filtered in browser |
| Tenant isolation | TESTED | TenantIsolationTests (session tampering, cross-school ids, switching) |
| School registration → Head Admin | VERIFIED | Web flow test + browser |
| Admin join via invite link | VERIFIED | Tests + browser (mobile) |
| Teacher join via teacher code | VERIFIED | Tests + browser |
| Email invitations (parents etc.) | VERIFIED | Tests + browser (created; email "not configured" path shown honestly) |
| Head Admin / Admin removal rules | TESTED | RemovalRuleTests |
| School configuration (profile, branding colour, timezone) | VERIFIED | Page loads and saves; brand colour applied |
| User management (list, search, filter, change role, remove) | VERIFIED | Tests + browser |
| Teacher code / admin link rotation | TESTED | JoiningTests, PermissionTests |
| Multi-school users + school switcher | TESTED | `test_multi_school_user_can_switch` |
| Dashboard framework (role-aware, real data only) | VERIFIED | Browser: head vs teacher dashboards |
| Navigation (30 modules, 8 groups + platform, permission-aware) | VERIFIED | `test_head_navigation_has_29_school_modules`; browser |
| Design system (tokens, components, responsive) | VERIFIED | Screenshots desktop + 390px mobile |
| Audit logging (append-only, redaction, viewer) | TESTED | AuditTests |
| Super Admin Console (directory, suspend/reactivate, audit, integrations) | TESTED | PlatformConsoleTests |
| Integration registry (status, never shows secrets) | TESTED | `test_integrations_never_return_values` |
| Health check `/healthz` | VERIFIED | Production-mode check returns 200 with DB status |
| Render deployment config | IMPLEMENTED | `render.yaml`, `build.sh`; **not yet deployed to a live Render service** |
| Custom role editor | PLANNED | Roles are DB rows already; UI not built |
| Email verification on sign-up | PLANNED | See KNOWN_ISSUES |
| Owner-only cost meter & live-user counter | PLANNED | Needs Phase G usage records; `PLATFORM_OWNER_EMAIL` + `User.is_platform_owner` already in place |

## Phase B — Student & Family Core (Sprint 2)

| Feature | Status | Evidence |
|---|---|---|
| Student records + auto admission numbers (per-school prefix, locked sequence) | TESTED | RegistrationTests |
| Single-student registration (with optional first guardian) | VERIFIED | Tests + browser |
| Family registration / create family during enrollment / link existing family | VERIFIED | Auto-family on link; "register a child into this family"; sibling by same phone reuses guardian (browser: +234 vs 0 format) |
| Duplicate-guardian prevention (email or normalised phone, per school) | TESTED | `test_second_child_same_phone_reuses_guardian_and_family`, admissions sibling test |
| Admissions (record → review → accept/reject; accept creates student + guardian link) | VERIFIED | AdmissionsTests + browser |
| Student 360 (profile, guardians & access, family & siblings, portal login, history) | VERIFIED | Browser; teacher sees no guardian contacts (test) |
| Student status changes (withdrawn, graduated, transferred) | TESTED | `test_status_change_audited` |
| FamilyLink staff: families, guardians, verification queue, link/unlink, per-link access settings | VERIFIED | Tests + browser |
| Guardian verification (method required, who/when recorded, reversible) | VERIFIED | Tests + browser |
| Custody restrictions (note required, blocks all access immediately) | VERIFIED | Test + browser (child disappeared from parent portal) |
| Per-aspect guardian permissions (results / fees / attendance / pick-up / emergency) | TESTED | `test_aspect_flags` (data pages arrive with Phases C/F) |
| Multiple guardians per child, multiple children per guardian | TESTED | GuardianAccessTests |
| Relationship history (ended links kept, re-link allowed) | TESTED | `test_ended_link_removes_access_and_keeps_history` |
| Parent portal (My children) with child switching | VERIFIED | Tests (incl. session tampering) + browser on 390px phone |
| Guardian portal invitations (links login to guardian record) | VERIFIED | Tests + browser |
| Teacher-who-is-a-parent keeps role and gains "My children" | TESTED | `test_teacher_who_is_also_parent_keeps_teacher_role` |
| Student portal (own record) + student invitations | TESTED | `test_student_portal_invite` |
| Role upgrade on deploy (new permissions added to existing schools, custom changes kept) | TESTED | RoleUpgradeTests; ran on a Phase A Postgres DB (9 grants, then 0) |
| Family notifications | PLANNED | Needs notification service (Phase D) |
| Student documents & photos | PLANNED | Needs secure file storage (Phase E) |
| Guardian/family merge tool | PLANNED | See KNOWN_ISSUES |

## Later phases

| Module | Phase | Status |
|---|---|---|
| Academics (sessions, terms, classes, subjects, timetable) | C | PLANNED |
| Teachers & Staff | C | PLANNED |
| Attendance | C | PLANNED |
| Assessments, exams, results, report cards | C | PLANNED |
| School Connect, notifications, events, realtime | D | PLANNED |
| Classroom Activity Centre | E | PLANNED |
| Finance, Paystack, subscriptions & entitlements, Campus Store | F | PLANNED |
| Universal AI Workspace (OpenAI, tools, confirmations) | G | PLANNED |
| Library, Transport, Boarding, Health, HR, Procurement, Facilities, Security, Clubs, Certificates, Complaints | H | PLANNED |
| Reports & Analytics, search, insights | I | PLANNED |
| Production readiness (pen test, load test, backups, monitoring, pilot) | J | PLANNED |
