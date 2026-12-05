# Deployment (Render + Supabase), step by step

## 1. Supabase database
1. supabase.com → New project. Region: pick the one closest to your Render region (e.g. Frankfurt for both). Save the database password somewhere safe.
2. Project → **Connect** → copy the **Session pooler** connection string (it starts `postgresql://postgres.<ref>:...@aws-...pooler.supabase.com:5432/postgres`). Replace `[YOUR-PASSWORD]` with your password.
   - Use the *Session pooler*, not "Direct connection" (direct is IPv6-only and Render can't reach it) and not the *Transaction pooler* on port 6543 (it breaks some Django database features).

## 2. Code on GitHub
Push this folder to a **private** GitHub repo. Make sure `.env` is not committed (`git status` should not list it).

## 3. Render service
1. render.com → **New → Blueprint** → choose the repo. Render reads `render.yaml`.
2. When asked, fill in:
   - `DATABASE_URL` = the Supabase session-pooler string from step 1
   - `PLATFORM_OWNER_EMAIL` = your email
   - `RESEND_API_KEY`, `EMAIL_FROM` = optional now (password reset and invitation emails need them)
   - `OPENAI_API_KEY` = optional now (nothing uses it until Phase G)
3. Click **Apply**. The build runs `build.sh`: install → collect static → migrate → cache table → permissions → RLS lock-down.
4. When it's live, open `https://<your-service>.onrender.com/healthz`: you should see `{"status": "ok", "database": true}`.

## 4. Create your Super Admin account
Render → your service → **Shell**:
```bash
python manage.py createsuperuser
```
Enter your email (the same as `PLATFORM_OWNER_EMAIL`), your name and a strong password. Then sign in and open `/platform/`.

## 5. Custom domain (optional)
Render → Settings → Custom Domains → add `portal.yourdomain.ng`, set the DNS record it shows, then add `DJANGO_CSRF_TRUSTED_ORIGINS=https://portal.yourdomain.ng` and `DJANGO_ALLOWED_HOSTS=portal.yourdomain.ng` in Environment.

## Every later deploy
Push to the main branch; Render rebuilds and re-runs `build.sh` (all steps are safe to repeat).

## Backups and recovery
- Supabase takes daily backups on paid plans (Project → Database → Backups). On the free plan, run `pg_dump` yourself regularly.
- To restore: Supabase backup restore, or `psql "$DATABASE_URL" < backup.sql`, then redeploy.
- Backup verification is a Phase J task: restore into a scratch project and run the tests against it.

## Local development
See README.md.
