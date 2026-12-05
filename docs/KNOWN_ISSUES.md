# Known issues and limitations

| # | Issue | Impact | Plan |
|---|---|---|---|
| K1 | Not yet deployed to a live Render + Supabase project | Deploy steps are written and the build was tested locally on Postgres 16, but not on Render itself | Sprint 2, step 1 |
| K2 | No email verification on sign-up | Someone could register with an address they don't own (they still can't reach any school data without a code, link or invitation) | Sprint 2 |
| K3 | Emails (invitations, password reset) need `RESEND_API_KEY`; Resend delivery not tested with a live key | Without it, invitation links must be copied by hand; reset emails aren't sent (the app says so) | Add key, send a real test |
| K4 | No custom-role editor UI | Roles can't be changed from the app yet (they are DB rows) | Sprint 2 |
| K5 | No two-factor authentication | Weaker protection for Head Admin / platform accounts | Phase J (or earlier for platform admins) |
| K6 | No Content-Security-Policy header yet | Defence-in-depth only; no inline user content is rendered unsafely | Phase J |
| K7 | Entitlements/subscriptions not built | Navigation is gated by role only, not by plan | Phase F |
| K8 | Owner cost meter + live-user counter not built | — | After Phase G usage records exist |
| K9 | Removed members can't be re-added through the join flows | They see "contact the school"; an admin re-add action is needed | Sprint 2 |
| K11 | Teachers can see the whole student directory (basic fields only) | Should be limited to their classes | Phase C (teacher assignments) |
| K12 | `current_class` is free text | No class lists, timetables or promotions yet | Phase C replaces it with real classes via a data migration |
| K13 | No tool to merge duplicate guardians/families created by mistake | Staff must end wrong links by hand | Sprint 3 |
| K14 | Guardian invitations need an email address | Parents without email can't get a login yet | SMS/WhatsApp invitations in Phase D |
| K15 | No student photos or documents | — | Needs secure storage (Phase E) |
| K10 | 24 of 30 modules are "not yet built" pages | Clearly labelled; no fake buttons | Phases B–J |
