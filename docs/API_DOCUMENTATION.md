# Routes (Phase A)

Server-rendered HTML endpoints. All POSTs need a CSRF token. "Perm" is the permission checked server-side.

| Method | Path | Perm | Purpose |
|---|---|---|---|
| GET | `/` | public | Landing + four-option sign-up popup |
| GET | `/healthz` | public | `{"status","database"}`; 503 if DB down |
| GET/POST | `/accounts/login/` | public | Email + password; throttled |
| POST | `/accounts/logout/` | signed in | |
| GET/POST | `/accounts/password-reset/…` | public | Django reset flow via Resend |
| GET/POST | `/accounts/register-school/` | public | New school; caller becomes Head Admin |
| GET/POST | `/accounts/join/admin/<token>/` | public | Join as Admin via Head Admin's link |
| GET/POST | `/accounts/join/teacher/` | public | Join as Teacher with teacher code |
| GET | `/accounts/join/parent/` | public | Explains parent invitation |
| GET/POST | `/accounts/invite/<token>/` | public | Accept single-use invitation |
| GET | `/accounts/no-school/` | signed in | No membership / school suspended |
| POST | `/accounts/switch-school/` | member of target | Change active school |
| GET | `/app/` | member | Dashboard |
| GET | `/app/m/<module>/` | `<module>.view` | Module page (or "not yet built") |
| GET | `/accounts/settings/` | member | Settings hub |
| GET/POST | `/accounts/settings/profile/` | member | Own profile |
| GET/POST | `/accounts/settings/school/` | `school.settings` | School profile & branding |
| GET | `/accounts/settings/members/` | `users.manage` | Members list (search, filter) |
| POST | `/accounts/settings/members/<id>/remove/` | `users.manage` + rules | Remove member |
| POST | `/accounts/settings/members/<id>/role/` | `users.manage` + rules | Change role |
| GET/POST | `/accounts/settings/invitations/` | `users.manage` | Create/list invitations |
| POST | `/accounts/settings/invitations/<id>/revoke/` | `users.manage` | Revoke |
| GET/POST | `/accounts/settings/join-codes/` | `join.teacher_code` / `join.admin_link` | View/rotate codes |
| GET | `/accounts/settings/roles/` | `roles.view` | Roles & permissions |
| GET | `/accounts/settings/audit-log/` | `audit.view` | School audit log |
| GET | `/accounts/integrations/` | `integrations.view` | Provider status |
| GET | `/platform/` · `/platform/schools/` · `/platform/schools/<id>/` · `/platform/audit/` | platform admin | Super Admin Console |
| POST | `/platform/schools/<id>/status/` | platform admin | Suspend / reactivate |

A JSON API (for mobile apps, Paystack webhooks, AI tools) will be added under `/api/` when a module needs it, documented here.
