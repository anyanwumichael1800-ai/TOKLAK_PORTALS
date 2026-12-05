# Changelog

## 0.2.0 — 2026-12-05 — Sprint 2: Phase B Student & Family Core
- New apps: `students` (students, admissions) and `familylink` (families, guardians, guardian links, access rules).
- Admission numbers: per-school prefix + year + locked sequence; manual numbers allowed and checked.
- Registration with optional guardian; sibling detection by email or Nigerian-normalised phone (no duplicate guardians).
- Admissions workflow: record, review, accept (creates student + guardian link) or reject with reason.
- Student 360 page; status changes; student portal login invitations.
- FamilyLink: family directory, guardian records, verification (method + who/when), per-link access flags, custody restrictions, ending links with history.
- Parent portal with child switching (validated on every request); student "My record" portal.
- Invitations can target a guardian or student record; teacher-parents keep their staff role.
- `sync_permissions` now also adds new permissions to existing schools' system roles (never removes).
- Dashboard: student, admissions and verification KPIs; parent and student cards.
- Fix: verification and student edits save only their own fields (a stale save could have unlinked a login).
- 95 automated tests (SQLite + Postgres 16).

## 0.1.0 — 2026-12-05 — Sprint 1: Phase A Foundation
- New Django project: core, tenants, accounts, navigation, dashboard, platform_admin apps.
- Multi-tenant schools with server-verified tenant resolution and school switching.
- Four sign-up doors: Head Admin (register school), Admin (invite link), Teacher (teacher code), Parent (email invitation).
- Per-school roles from 11 templates; permission codes seeded from the module registry.
- Head Admin protections and Admin-management rules.
- Member management, invitations, join-code rotation, roles viewer, school profile & branding, personal profile.
- Append-only audit log with secret redaction; school and platform viewers.
- 30-module navigation in 8 groups + Super Admin Console; honest "not yet built" pages.
- Role-aware dashboard using real data only.
- Super Admin Console: overview, school directory, suspend/reactivate, audit log, integration status.
- Integration registry for all spec providers (status only, never values).
- Login throttling, password reset via Resend, security headers, POST-only logout.
- Supabase hardening command (RLS deny-all on public tables).
- Render blueprint, build script, health check.
- 54 automated tests (SQLite + Postgres 16).
