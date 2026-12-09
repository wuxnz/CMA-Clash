# Deploy CMA Clash: Vercel (frontend) + Render (backend)

CMA Clash is a **split stack**: the SvelteKit UI can run on [Vercel](https://vercel.com), but **FastAPI, PostgreSQL, Redis, Meilisearch, and Socket.IO** must run outside Vercel. Without rewrites or a public API URL, browser calls to `/api/...` on Vercel alone will 404.

## Vercel (frontend)

1. **Root directory:** `frontend`
2. **Environment variables:**

| Variable | Example | Purpose |
|----------|---------|---------|
| `BACKEND_URL` | `https://cmaclash-api.onrender.com` | Build-time `vercel.json` rewrites to your Render API |
| `API_URL` | `https://cmaclash.com` | SSR auth refresh (`hooks.server.ts`); use your custom domain, not the backend URL |
| `PUBLIC_SOCKET_URL` | `https://cmaclash-api.onrender.com` | Direct Socket.IO (recommended) |

3. Build: `node scripts/write-vercel-config.mjs && pnpm run build:app` (default in `package.json` when using this repo’s frontend).

`BACKEND_URL` must be HTTPS with no trailing slash.

### Private launch headers

Checked-in `frontend/vercel.json` (used when Vercel **Root Directory** is `frontend`) adds `X-Robots-Tag: noindex, nofollow` and API rewrites to your Render host. The build script refreshes rewrites in **`frontend/vercel.json`** and in the repo-root **`vercel.json`** (if that file exists) from `BACKEND_URL`, defaulting to `https://cmaclash-api.onrender.com`. Do not commit placeholder hosts such as `api.example.com` — they cause Vercel `DNS_HOSTNAME_EMPTY`.

### Socket.IO

Vercel rewrites are unreliable for long-lived WebSockets. For live games, set `PUBLIC_SOCKET_URL` to your API host and enable CORS on the backend.

---

## Render (backend) — Blueprint

Use the repo-root [`render.yaml`](../render.yaml) (**New → Blueprint** in Render).

### What the blueprint creates (default: free plans)

| Resource | Render type | Notes |
|----------|-------------|--------|
| `cmaclash-api` | Docker web service | Root `Dockerfile`, `render_start.sh` (migrations + seed + `uvicorn --proxy-headers`) |
| `cmaclash-db` | PostgreSQL | **Legacy.** Free Render databases expire after 30 days, so the API now uses **Neon** via `DB_URL` (see below). Delete it once its data is copied. |
| `cmaclash-redis` | Key Value (Redis) | Sessions / cache |
| `cmaclash-meilisearch` | Docker image web service | `MEILI_MASTER_KEY` auto-generated; API uses `MEILISEARCH_URL` (`RENDER_EXTERNAL_URL`) + `MEILISEARCH_API_KEY`. **Ephemeral** on free tier; index rebuilt from Postgres when API starts |

### Free-tier limits that affect you

- **Spin-down:** Free web services sleep after ~15 minutes of no traffic. First request is slow; **Socket.IO live games** need the API awake (paid instance or external keep-alive).
- **Ephemeral disk:** `STORAGE_BACKEND=local` and `STORAGE_PATH=/var/data/uploads` **do not persist** across deploys or restarts. Uploaded quiz media is lost unless you use **S3** (`STORAGE_BACKEND=s3` + keys) or attach a **paid disk** to the API service.
- **Meilisearch:** Free Meilisearch loses its index on redeploy; the API re-syncs public quizzes from Postgres when Meilisearch is reachable. If Meilisearch is down, the API **still starts**; search returns empty results until sync succeeds.
- **Persistent Meilisearch (paid):** Replace the Meilisearch service with a `pserv` + `disk` (see [Render disks](https://render.com/docs/disks)) and point `MEILISEARCH_URL` at that host.

### Values you must enter when applying the blueprint

Render prompts for these (`sync: false`):

| Variable | What to enter |
|----------|----------------|
| `ROOT_ADDRESS` | Public site URL, e.g. `https://cmaclash.com` (no trailing slash). Used for emails, OAuth callbacks, QR links. |
| `CORS_ORIGINS` | Comma-separated browser origins, e.g. `https://cmaclash.com,https://cmaclash.vercel.app` (keep the Vercel hostname if you still serve previews there) |

Render auto-generates **`SECRET_KEY`** and **`MEILI_MASTER_KEY`** (on the Meilisearch service; copied to the API as `MEILISEARCH_API_KEY`). Redis uses **`ipAllowList: []`** so only private-network access is allowed.

### Database: Neon Postgres

`DB_URL` is set in the Render dashboard (`sync: false`) to a **Neon** connection string.

- Use Neon's **direct** connection string (host without `-pooler`), ending in `?sslmode=require`:
  `postgresql://USER:PASSWORD@ep-xxxx.REGION.aws.neon.tech/neondb?sslmode=require`.
  The API's async driver and Alembic both need SSL; the app passes `sslmode` to the async driver itself.
  The direct host avoids PgBouncer quirks with migrations and prepared statements, and this app needs few connections.
- Put Neon in the same area as the Render services when you can (Render: Oregon → Neon AWS `us-west-2`).
  Every query crosses the network between them.

#### Copying data from the old Render database

Do this **before** pointing `DB_URL` at Neon, so the first deploy migrates the copied data instead of creating
empty tables. Needs PostgreSQL 16+ client tools (or Docker).

```sh
# 1. Render dashboard → cmaclash-db → Connect → External Database URL
#    (an expired free database must be upgraded first; Render blocks connections to it).
RENDER_URL='postgresql://...render.com/classquiz'
NEON_URL='postgresql://...neon.tech/neondb?sslmode=require'   # direct host, no -pooler

# 2. Dump and restore (schema, data, and the Alembic version table).
pg_dump "$RENDER_URL" --format=custom --no-owner --no-privileges --file=cmaclash.dump
pg_restore --no-owner --no-privileges --dbname="$NEON_URL" cmaclash.dump

# Without local tools:
# docker run --rm -v "$PWD":/w -w /w postgres:17 sh -c \
#   'pg_dump "$0" -Fc --no-owner --no-privileges -f cmaclash.dump && pg_restore --no-owner --no-privileges -d "$1" cmaclash.dump' \
#   "$RENDER_URL" "$NEON_URL"

# 3. Check row counts match, e.g.:
psql "$NEON_URL" -c 'select count(*) from users; select count(*) from quiz; select version_num from alembic_version;'
```

Then set `DB_URL` on `cmaclash-api` and redeploy. `render_start.sh` runs `alembic upgrade head`, which adds any
newer tables (such as the AI tutor's) on top of the copied data.

If the API already started once against an empty Neon database, clear it before restoring:
`psql "$NEON_URL" -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;'`.

Other important defaults are set in the blueprint:

- `SKIP_EMAIL_VERIFICATION=true` (set to `false` once email delivery is configured)
- `COOKIE_CROSS_SITE=true` (required for Vercel ↔ Render cookies)
- `AUTO_SEED_CONTENT=true`
- `STORAGE_BACKEND=local`

### Email verification (optional until you disable `SKIP_EMAIL_VERIFICATION`)

Verification links point at `${ROOT_ADDRESS}/account/verify?token=…` (48h JWT). Configure **one** transport:

| Variable | Purpose |
|----------|---------|
| `RESEND_API_KEY` | Send via [Resend](https://resend.com) HTTP API (recommended on Render) |
| `MAIL_FROM` | From header, e.g. `CMA Clash <noreply@yourdomain.com>` (required for Resend verified domain) |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_ADDRESS` | Classic SMTP (also used as fallback `From` if `MAIL_FROM` is unset) |

If no transport is configured, the API **logs** the verification URL instead of crashing (fine for dev). Set `SKIP_EMAIL_VERIFICATION=false` only after `ROOT_ADDRESS` and mail env vars are correct.

### After Render deploys

1. Copy the API URL: `https://cmaclash-api.onrender.com` (or your custom domain).
2. On **Vercel**, set `BACKEND_URL` and `PUBLIC_SOCKET_URL` to that URL; set `API_URL` to `https://cmaclash.com` (or your custom domain).
3. Redeploy Vercel so rewrites regenerate.

### Health check

Render uses `GET /api/v1/health` → `{"status":"ok"}`.

---

## Alternative: cross-origin API (no Vercel rewrites)

Host UI and API on different domains and configure:

**Backend `.env`:**

```env
ROOT_ADDRESS=https://cmaclash.com
CORS_ORIGINS=https://cmaclash.com,https://cmaclash.vercel.app
COOKIE_CROSS_SITE=true
```

Cookies use `SameSite=None; Secure`. You must serve the API over HTTPS.

## Other backend hosting

You can also run the API on a VPS (see `docker-compose.yml`), Railway, Fly.io, etc. Minimum services: PostgreSQL, Redis, Meilisearch, and `uvicorn classquiz:app --host 0.0.0.0 --port 8000 --proxy-headers`.

---

## Local development

1. `docker compose -f docker-compose.dev.yml up -d db redis meilisearch caddy`
2. API on `:8000`, `API_URL=http://localhost:8080 pnpm dev` in `frontend/`
3. Open **http://localhost:8080**

Vite dev also proxies `/api` to `:8000` if you use `:3000` directly.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Login 404 on Vercel | Set `BACKEND_URL` to Render API; redeploy frontend |
| Logged out after login | Set Vercel `API_URL` to `https://cmaclash.com`; set Render `ROOT_ADDRESS` + `CORS_ORIGINS` (include `https://cmaclash.vercel.app` if needed) |
| Live game disconnects | Render free spin-down; use `PUBLIC_SOCKET_URL` + paid API or keep-alive |
| Uploads disappear | Expected on free + `local` storage; switch to S3 or a persistent disk |
| No Register link | `VITE_REGISTRATION_DISABLED=true` hides register unless explicitly enabled |
