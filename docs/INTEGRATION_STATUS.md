# Integration status

Live status is on the **Integrations** page in the app and on the Super Admin Console. "Configured" = credentials present; it is never shown as "Verified" until a safe live test exists.

| Provider | Level | Status in this build | Used by | Live test |
|---|---|---|---|---|
| Supabase Postgres | Required (prod) | Code ready; tested on Postgres 16 locally | Everything | `/healthz` |
| Resend | Optional | Code ready (invitations, password reset); not tried with a live key | Email | Planned: send to owner address |
| OpenAI | Optional | Not used yet | AI Workspace (G) | — |
| Paystack | Optional | Not used yet | Payments (F) | — |
| Supabase API (storage/realtime) | Optional | Not used yet | Files (E/G), realtime (D) | — |
| Termii, FCM, WhatsApp, Daily/Agora, Google Maps, Sentry, PostHog, Google Cloud Vision | Optional | Not used yet | See PROVIDER_DEPENDENCIES.md | — |
