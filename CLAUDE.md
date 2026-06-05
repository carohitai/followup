# CLAUDE.md

Guidance for AI assistants (and humans) working in this repository.

## What this is

**Followup Studio** is a single-tenant internal web app for **Kolte Associates** to
track daily follow-ups with vendors, contractors, and professionals (and the
"masters" data behind them) for a house-construction / business operation. It
was built around an in-house "House — Vendor Follow-up Tracker".

The whole UI is one static `index.html` file. A small set of Vercel serverless
functions under `api/` provide authentication (Microsoft Entra ID SSO), shared
key-value persistence (Upstash Redis), and a directory-users lookup (Microsoft
Graph). There is **no build step and no frontend framework** — vanilla JS, hand-
written CSS, server-rendered nothing. Deployed on Vercel at
`https://followup-tau.vercel.app`.

## Repository layout

```
.
├── index.html          # The entire client app: markup, CSS, and JS in one file (~2.5k lines)
├── api/                # Vercel serverless functions (Node, ESM)
│   ├── kv.js           # GET/POST shared key-value store backed by Upstash Redis (auth-gated)
│   ├── users.js        # GET cached list of active Entra directory users (auth-gated)
│   └── auth/
│       ├── login.js    # Starts OAuth2 + PKCE flow, redirects to Microsoft
│       ├── callback.js # OAuth callback: token exchange, domain gating, sets session cookie
│       ├── me.js       # Returns the current signed-in user from the session JWT
│       └── logout.js   # Clears the session cookie
├── lib/                # Shared server-side helpers (imported by api/*)
│   ├── auth.js         # Cookies, session JWTs (jose), PKCE, id-token verify, domain allowlist
│   └── graph.js        # Microsoft Graph app-only token + directory user listing
├── package.json        # Deps only: @upstash/redis, jose. No scripts.
├── README.md           # Deployment / env-var / Entra setup runbook
└── .gitignore          # node_modules, .vercel, .env*
```

There is **no `vercel.json`** — the project relies on Vercel's zero-config
defaults: static files served from the repo root, and any `.js` file under
`api/` becomes a serverless function at the matching path (`api/kv.js` →
`/api/kv`, `api/auth/callback.js` → `/api/auth/callback`).

## Architecture & data flow

### Authentication (Microsoft Entra ID SSO)

1. On load, `index.html`'s `authGate()` IIFE calls `/api/auth/me`. If it returns
   401, the page replaces its body with a "Sign in with Microsoft" screen; the
   real app (`window.__startApp`) only boots when `me` returns a user.
2. `/api/auth/login` generates `state` + a PKCE `verifier`, stashes them in
   short-lived cookies, and 302s to Microsoft's authorize endpoint
   (`scope: openid email profile offline_access`, `prompt: select_account`).
3. `/api/auth/callback` validates `state`, exchanges the code for tokens,
   verifies the `id_token` against Entra's JWKS (`verifyIdToken`), and **gates by
   email domain** via `isAllowedEmail`. Disallowed domains get a 403 HTML page.
   On success it mints a signed session JWT (HS256, `SESSION_SECRET`, 7-day
   expiry) and sets it as the `session` HttpOnly cookie, then 302s to `/`.
4. Every protected API (`kv`, `users`) calls `readSession(req)` first and returns
   401 if there is no valid session cookie.

The domain allowlist comes from `ALLOWED_EMAIL_DOMAINS` (comma-separated),
defaulting to `kolteassociates.in`. Logic lives in `lib/auth.js`.

### Persistence (`window.storage` + Upstash Redis)

`index.html` defines a global `window.storage` object with `get(key, shared)` and
`set(key, value, shared)`. The `shared` flag routes storage:

- **`shared: true`** → `/api/kv` (Upstash Redis). One shared dataset visible to
  every signed-in user. Used for all real app data.
- **`shared: false`** → browser `localStorage`. Per-browser, per-user. Used only
  for local UI preferences.

`/api/kv` stores **string values only** (the client `JSON.stringify`s before
`set` and `JSON.parse`s after `get`). `GET` returns `{ value }` or 404;
`POST` takes `{ key, value }`.

Shared Redis keys (defined as `K_*` constants near the top of `__startApp`):

| Key | Holds |
| --- | --- |
| `tasks-data` | JSON array of task objects |
| `vendors-data` | JSON array of vendor objects |
| `masters-units` | JSON array of unit/company names |
| `masters-expense-heads` | JSON array of expense-head strings |
| `masters-description-types` | JSON array (Vendor/Contractor/Professional/Other…) |
| `masters-allottees` | JSON array of manually-added allottee names |
| `vendor-seed-v2-applied` | `"true"` flag; gates the one-time 79-row vendor seed |
| `graph:directory-users` | (set by `api/users.js`) 10-min cache of Entra users |

### Directory users (Microsoft Graph)

`/api/users` returns the list of **active** Entra users (`accountEnabled eq true`)
for populating the "Allotted to" dropdown. `lib/graph.js` obtains an **app-only**
token (client-credentials, `https://graph.microsoft.com/.default`) and pages
through `/v1.0/users`. Results are cached in Redis under `graph:directory-users`
for 600s; `?refresh=1` bypasses the cache. The dropdown merges Graph users with
the manually-maintained `masters-allottees` list (for people not in Entra).

> Note: app-only Graph access requires the Entra app registration to have
> `User.Read.All` (Application) permission with admin consent. This is a
> deployment/permission concern, not visible in the code.

### Client app structure (`index.html`)

- A single big IIFE assigned to `window.__startApp`, run after auth succeeds.
- **State** lives in one plain `state` object (tasks, vendors, the four masters,
  `graphUsers`, current filters, active tab/subtab, `currentUser`).
- **Two top-level tabs**: **Tasks** and **Masters**. Masters has subtabs:
  Vendors, Units, Expense Heads, Description Types, Allottees.
- Rendering is **full re-render** via `renderAll()` (and per-section `render*`
  functions) writing `innerHTML` — there is no virtual DOM or diffing.
- `loadAll()` loads everything in parallel, runs migrations, applies the vendor
  seed if needed, assigns missing task IDs, then renders.
- A `setInterval` (20s) re-fetches `tasks`/`vendors` and re-renders if they
  changed server-side (cheap multi-user sync), but skips while an input/textarea
  is focused to avoid clobbering in-progress edits.
- `fetchGraphUsers()` runs after `loadAll()` to populate the allottees dropdown.

## Domain model & conventions

### Task IDs (`generateTaskId`)

Tasks get a human ID in **`ddmm/nn`** format — day+month of creation, then a
serial that **resets each day** (e.g. `2004/01` = 1st task created on 20 April).
The serial is computed from existing tasks sharing the `ddmm` prefix.
`assignMissingTaskIds()` back-fills IDs for legacy tasks in creation order. Any
new task-ID input is validated against `/^\d{4}\/\d{1,3}$/`.

### Migrations

`migrateTask` and `migrateVendor` normalize every loaded record to the current
shape with sensible defaults (handling renamed/legacy fields like `poc` →
`pointOfContact`, `category` → `scope`). **When you add or rename a field on a
task or vendor, update the corresponding migrate function** so old records in
Redis don't break.

### Audit fields

Records carry `createdBy` / `updatedBy` / `createdAt` / `updatedAt`. The acting
user is `state.currentUser`, derived from the signed-in user's name/email in
`applySignedInUser()`. Seeded vendors use `"System (seed)"`.

### Vendor seed

`SEED_VENDORS` (~79 rows of real Kolte Associates vendors, inline in
`index.html`) is applied **once** when `vendor-seed-v2-applied` is absent. Don't
re-trigger it by clearing that flag in production — it overwrites `vendors-data`.

### Masters

Units, expense heads, description types, and allottees are user-editable lists
driven by `MASTER_CONFIG`. `DEFAULT_UNITS` and `DEFAULT_DESC_TYPES` seed empties.
Expense heads also auto-absorb any `expenseHead` found on existing vendors
(`getExpenseHeads`).

## Coding conventions

- **Vanilla everything.** No framework, no bundler, no TypeScript, no CSS
  preprocessor. Keep it that way unless the user explicitly asks otherwise.
- **One file for the client.** New UI, styles, and logic go inside `index.html`
  (CSS in the single `<style>` block in `<head>`; logic inside `__startApp`).
- **ESM on the server.** `api/` and `lib/` use `import`/`export` (the functions
  run on Vercel's Node runtime). Each `api/*.js` exports a default
  `handler(req, res)`.
- **Always escape user content** before injecting into HTML — use the existing
  `escapeHtml` / `escapeAttr` helpers. The app builds DOM via `innerHTML`
  strings, so this matters.
- **Auth-gate every new API.** Any new endpoint that touches shared data must
  start with `const session = await readSession(req); if (!session) return
  res.status(401)...`, mirroring `api/kv.js` and `api/users.js`.
- **Shared vs local storage**: use `shared: true` for anything that should be the
  same for all users; `shared: false` only for local preferences.
- CSS uses design tokens (CSS custom properties in `:root`) and a warm
  paper/terracotta palette; fonts are Fraunces (display), Manrope (body),
  JetBrains Mono. Reuse the tokens (`--accent`, `--surface`, etc.) rather than
  hardcoding colors.
- `$`/`$$` are `querySelector`/`querySelectorAll` shorthands; `uid()` makes
  random IDs.

## Environment variables

Set in Vercel → Settings → Environment Variables (see `README.md` for the full
runbook). Required: `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`,
`MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET`, `MICROSOFT_TENANT_ID`,
`SESSION_SECRET`. Optional: `ALLOWED_EMAIL_DOMAINS` (default
`kolteassociates.in`), `AUTH_REDIRECT_URI` (override callback URL if auto-detect
misbehaves). All are read lazily inside `lib/auth.js` / `lib/graph.js`, which
throw clear errors when a required var is missing.

## Local development & testing

There is **no test suite, linter, or build script** — `package.json` has no
`scripts`. The app is designed to run on Vercel, and most behavior depends on the
serverless functions plus live Microsoft/Upstash credentials, so:

- **Static preview**: opening `index.html` directly will immediately show the
  login screen (because `/api/auth/me` 404s locally) — useful only for CSS/markup
  tweaks, not real flows.
- **Full local run**: use the Vercel CLI (`vercel dev`) with a `.env.local`
  containing all the env vars above; this serves `index.html` and the `api/`
  functions together. `.env*` is gitignored — never commit secrets.
- **Verifying changes**: since there are no automated tests, manually exercise the
  affected flow (sign-in, add/edit task, masters edit, export/import) and watch
  the in-app sync status indicator and the browser console.

When you change anything in `api/` or `lib/`, remember a Vercel redeploy must
install deps (the README notes unchecking "Use existing Build Cache" so `jose`
and `@upstash/redis` install).

## Git & PR workflow

- Develop on the feature branch you were assigned; create it locally if needed.
- Commit with clear messages; push with `git push -u origin <branch>`.
- After pushing, open a **draft** pull request if one doesn't already exist.
- Do not commit secrets or `.env*` files.

## Gotchas

- **`/api/kv` is a single shared namespace with no per-user isolation** — all
  signed-in users read/write the same `tasks-data`/`vendors-data`. Treat shared
  keys as global state.
- The 20s polling overwrites local `state.tasks`/`state.vendors` with the server
  copy when they differ — long edits should land in an input (skipped) or be
  saved promptly to avoid being replaced.
- Import (`Export backup` / `Import`) **replaces** all tasks and vendors after a
  confirm; it then re-saves to Redis for everyone. Be careful in production.
- Values in `/api/kv` must be strings; non-string POSTs are rejected with 400.
- `MICROSOFT_TENANT_ID` should be the real tenant ID for single-tenant; `common`
  is only for multi-tenant and changes issuer verification in `verifyIdToken`.
