# Changelog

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
