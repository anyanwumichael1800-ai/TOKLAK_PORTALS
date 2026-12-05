# Security

## In place (Phase A)
- **Tenant isolation**: school resolved from server session + DB membership check on every request; all lookups scoped to `request.school`; cross-school ids → 404. Tested against session tampering.
- **Authorization**: per-school DB roles/permissions; enforced in views and in `services.py` (not just hidden buttons).
- **Protected Head Admin**: DB constraint (one head per school) + service rules.
- **Supabase Data API closed**: RLS deny-all on every public table (`harden_supabase`, runs on each deploy).
- **Passwords**: Django PBKDF2 hashing; min 10 chars; common/numeric/similar-to-name rejected.
- **Login throttling**: 5 failures / 15 min per email+IP (shared DB cache); throttles are audited.
- **Sessions**: HttpOnly, SameSite=Lax, Secure in production, 12-hour lifetime; logout is POST-only.
- **Transport**: HTTPS redirect, HSTS, `X-Frame-Options: DENY`, nosniff, same-origin referrer policy.
- **CSRF** on all forms; **XSS**: Django auto-escaping, no `|safe` on user data; brand colour validated as hex.
- **Open redirect** blocked on `?next=`.
- **Audit log** append-only; metadata keys containing password/secret/token/key/code are redacted.
- **Secrets** only from environment; never displayed (integration page shows presence only); `.env` git-ignored; production refuses to boot without `DJANGO_SECRET_KEY`.
- **Django admin** disabled unless `DJANGO_ADMIN_PATH` is set to a secret path.
- **Parents cannot self-register**; invitations are single-use, email-bound, expire in 7 days.
- **No third-party scripts** at runtime (Alpine.js vendored).

## Children's data (Phase B)
- A guardian sees a child only if: their guardian record is linked to their login **in this school**, the school has **verified** them, the link is **active**, and it is **not custody-restricted**. One function (`familylink/access.py`) decides this; every portal view uses it.
- The selected child is re-validated on every request, so ending a link, removing verification or adding a custody restriction takes effect on the next page load.
- Parents cannot self-register or self-verify; accepting an admission never verifies a guardian.
- Teachers can see the student directory but not guardian contacts, addresses or family details.
- Custody restrictions require a written note; verification records method, who and when; all are audited.

## Credential rotation
1. Create the new key at the provider.
2. Update it in Render → Environment → Save (service restarts).
3. Confirm the Integrations page shows "Configured" and the feature works.
4. Revoke the old key at the provider.
Teacher code / admin link: rotate from Settings → Teacher code & admin link (old one stops working instantly).

## Open items
See KNOWN_ISSUES.md (email verification, 2FA, per-IP global rate limits, Content-Security-Policy header).
