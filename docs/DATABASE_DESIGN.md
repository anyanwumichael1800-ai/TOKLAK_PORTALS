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

## Phase B tables (implemented)

| Table | Purpose | Key constraints |
|---|---|---|
| `students_student` | Student record; interim free-text `current_class`; optional `family`, optional portal `user` | unique (`school`, `admission_number`); one student record per user per school |
| `students_application` | Admission application → `student` on acceptance | status submitted/under_review/accepted/rejected |
| `familylink_family` | Household grouping siblings and guardians | |
| `familylink_guardian` | Parent/guardian; optional `user`; verification status, method, by, at | one guardian record per user per school |
| `familylink_guardianrelationship` | Guardian ↔ student link with access flags and `custody_restricted`; ended links kept | at most one **active** link per guardian–student pair |

`tenants_school` gained `admission_number_prefix`, `next_admission_seq`. `accounts_invitation` gained optional `guardian`, `student`.

## Next (Phase C draft)
`academic_years`, `terms`, `classes` (replace `current_class` text via data migration), `subjects`, `teacher_assignments`, `enrollments`, `attendance_records`.

## Superseded Phase B draft
`students` (school, admission_no unique per school, names, dob, gender, status) · `families` · `guardians` (optional link to `accounts_user`) · `guardian_relationships` (student, guardian, relationship, is_primary, can_view_results, can_view_fees, custody_restricted, verified_at) · `enrollments` (student, class, academic_year, status).
