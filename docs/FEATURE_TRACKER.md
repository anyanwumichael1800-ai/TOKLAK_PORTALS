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

## Later phases

| Module | Phase | Status |
|---|---|---|
| Students / Student 360 / Admissions | B | PLANNED |
| FamilyLink (guardian verification, multiple children, child switching, custody) | B | PLANNED |
| Parent & student portals | B | PLANNED |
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
