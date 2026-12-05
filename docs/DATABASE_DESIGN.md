# Database design

Postgres (Supabase). All tables in `public`, RLS enabled deny-all (see ARCHITECTURE.md).

## Current tables (Phase A)

| Table | Purpose | Key constraints |
|---|---|---|
| `tenants_school` | The tenant: profile, branding, configuration, status, join credentials | `slug` unique; `teacher_join_code` unique; `admin_invite_token` unique |
| `accounts_user` | A person; email login | `email` unique; `is_platform_admin` flag |
| `accounts_permission` | Permission codes seeded from registry | `code` unique |
| `accounts_role` | Per-school role | unique (`school`, `key`) |
| `accounts_role_permissions` | Role ↔ permission | |
| `accounts_membership` | User ↔ school with one role; `is_head`; `status` active/removed | unique (`user`, `school`); **at most one `is_head=true` per school** (partial unique) |
| `accounts_invitation` | Single-use, email-bound, 7-day invitation | `token` unique |
| `core_auditlog` | Append-only action log | index (`school`, `-created_at`); ORM blocks update/delete |
| `toklak_cache` | Shared cache (login throttling) | created by `createcachetable` |

Removing a member sets `status=removed` (history preserved); nothing is hard-deleted.

## Conventions for new tables
- School-owned data subclasses `TenantScopedModel` (adds `school_id` FK, `created_at`, `updated_at`).
- Money: integer **kobo** (or `DecimalField(max_digits=14, decimal_places=2)`) plus `currency` — never floats.
- Consequential changes inside `transaction.atomic()`; financial records are never edited — use reversal/adjustment rows.
- Add indexes for every `(school_id, …)` filter used by list pages.

## Next (Phase B draft)
`students` (school, admission_no unique per school, names, dob, gender, status) · `families` · `guardians` (optional link to `accounts_user`) · `guardian_relationships` (student, guardian, relationship, is_primary, can_view_results, can_view_fees, custody_restricted, verified_at) · `enrollments` (student, class, academic_year, status).
