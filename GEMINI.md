# GEMINI.md — Scout

This file is the single source of truth for the Scout project. Read it fully before generating any code.

---

## Project Summary

Scout is a web-based personal email automation assistant with personality. It connects to multiple Gmail accounts via OAuth2, fetches emails on a schedule, classifies them using Google Gemini AI, applies priority scores, creates Gmail labels, and sends Telegram alerts for urgent messages. The tagline is "Your inbox, scouted." — the goal is zero manual inbox management across all your inboxes, wrapped in a tool that feels enjoyable to use.

Deployed on Google Cloud Platform: Cloud Run (backend), Cloud Storage + CDN (frontend), Firestore (database), Cloud Scheduler (scan trigger), Secret Manager (secrets). Designed to run entirely within GCP free tier for personal use.

---

## Tech Stack

### Frontend
| Package | Version | Purpose |
|---|---|---|
| React | 18.x | UI framework |
| Vite | 5.x | Build tool / dev server |
| React Router | 6.x | Client-side routing |
| TanStack Query | 5.x | Server state, caching, refetch |
| Zustand | 4.x | Lightweight global state (account switcher, auth) |
| Recharts | 2.x | Analytics charts |
| Tailwind CSS | 3.x | Styling |
| shadcn/ui | latest | Accessible component library |
| Axios | 1.x | HTTP client with interceptors |
| date-fns | 3.x | Date formatting |
| react-hot-toast | 2.x | Toast notifications |

### Backend
| Package | Version | Purpose |
|---|---|---|
| FastAPI | 0.111.x | Web framework |
| Uvicorn | 0.30.x | ASGI server |
| google-cloud-firestore | 2.x | Firestore database client |
| google-auth | 2.x | OAuth2 token handling |
| google-auth-oauthlib | 1.x | OAuth2 flow |
| google-api-python-client | 2.x | Gmail API client |
| google-cloud-secret-manager | 2.x | Pull secrets from GCP Secret Manager |
| google-generativeai | 0.7.x | Gemini AI SDK |
| httpx | 0.27.x | Async HTTP client (Telegram alerts) |
| python-jose | 3.x | JWT session tokens |
| slowapi | 0.1.x | Rate limiting middleware for FastAPI |
| pydantic | 2.x | Data validation (built into FastAPI) |
| pydantic-settings | 2.x | Settings management from env |
| loguru | 0.7.x | Structured logging |
| cryptography | 42.x | Fernet encryption for stored OAuth tokens |

### Infrastructure (Google Cloud Platform — all free tier)
| Service | Purpose | Free Tier Limit |
|---|---|---|
| Cloud Run | Hosts the FastAPI backend, scales to zero | 2M requests/month, 360K GB-sec/month |
| Cloud Storage | Serves the built React frontend (static files) | 5GB storage, 1GB egress/month |
| Cloud CDN | Fast global delivery of frontend assets | First 10GB egress/month free |
| Firestore | Document database — replaces SQLite entirely | 1GB storage, 50K reads/day, 20K writes/day |
| Cloud Scheduler | Triggers `POST /bot/scan` every 5 minutes via HTTP | 3 jobs free |
| Secret Manager | Stores all secrets (API keys, encryption keys) | 6 secrets, 10K access ops/month free |
| Artifact Registry | Stores Docker image for Cloud Run | 0.5GB free |
| GitHub Actions | CI pipeline — lint, test, build, deploy | 2000 min/month free |

**Why not Render/Railway:** Cloud Run scales to zero (no idle cost), Firestore needs no server management, Cloud Scheduler replaces APScheduler (no always-on process needed), and everything integrates natively with GCP IAM — no API key juggling between services.

**Architecture diagram:**
```
Browser
  └── Cloud Storage + CDN  (React frontend, static)
         │
         └── Cloud Run  (FastAPI backend)
               ├── Firestore  (all data)
               ├── Secret Manager  (keys + tokens at startup)
               └── Gmail / Gemini / Telegram  (external APIs)

Cloud Scheduler ──► POST /bot/scan  (every 5 min, per account)
```

---

## Project Structure

```
scout/
├── GEMINI.md                        ← this file
├── .env.example                     ← local dev env template
├── .env                             ← never commit this
├── .gitignore
│
├── backend/
│   ├── main.py                      ← FastAPI app entry point
│   ├── config.py                    ← pydantic-settings + Secret Manager loader
│   ├── firestore.py                 ← Firestore client + collection helpers
│   ├── dependencies.py              ← shared FastAPI dependencies (auth, rate limit)
│   ├── requirements.txt
│   ├── Dockerfile                   ← Cloud Run container
│   │
│   ├── routers/
│   │   ├── auth.py                  ← /auth/* endpoints
│   │   ├── accounts.py              ← /accounts/* endpoints (multi-account mgmt)
│   │   ├── emails.py                ← /emails/* endpoints
│   │   ├── bot.py                   ← /bot/* endpoints
│   │   ├── rules.py                 ← /rules/* endpoints
│   │   ├── settings.py              ← /settings/* endpoints (global settings)
│   │   ├── logs.py                  ← /logs/* endpoints
│   │   └── analytics.py             ← /analytics/* endpoints
│   │
│   ├── services/
│   │   ├── gmail.py                 ← Gmail API wrapper (fetch, label, mark read)
│   │   ├── classifier.py            ← Gemini batch classification
│   │   ├── rules_engine.py          ← Custom rule application
│   │   ├── alerter.py               ← Telegram alert sender
│   │   ├── scan.py                  ← Scan pipeline (called by Cloud Scheduler)
│   │   └── token_crypto.py          ← Fernet encrypt/decrypt for OAuth tokens
│   │
│   ├── schemas/
│   │   ├── account.py               ← Account request/response schemas
│   │   ├── email.py                 ← Email schemas
│   │   ├── rule.py                  ← Rule schemas
│   │   ├── scan_log.py              ← ScanLog schemas
│   │   └── settings.py              ← Settings schemas
│   │
│   └── tests/
│       ├── test_classifier.py
│       ├── test_rules_engine.py
│       ├── test_gmail.py
│       └── test_api.py
│
├── frontend/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   ├── package.json
│   │
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── router.tsx
│       │
│       ├── pages/
│       │   ├── Landing.tsx
│       │   ├── Login.tsx
│       │   ├── Dashboard.tsx
│       │   ├── Settings.tsx
│       │   ├── Log.tsx
│       │   └── Analytics.tsx
│       │
│       ├── components/
│       │   ├── layout/
│       │   │   ├── Sidebar.tsx
│       │   │   ├── AccountSwitcher.tsx  ← dropdown to switch active account
│       │   │   └── Layout.tsx
│       │   ├── dashboard/
│       │   │   ├── StatsBar.tsx
│       │   │   ├── FilterBar.tsx
│       │   │   ├── EmailList.tsx
│       │   │   ├── EmailRow.tsx
│       │   │   └── EmailDetail.tsx
│       │   ├── settings/
│       │   │   ├── AccountList.tsx      ← list + manage connected accounts
│       │   │   ├── RuleEditor.tsx
│       │   │   ├── TelegramConfig.tsx
│       │   │   └── ScheduleConfig.tsx
│       │   └── shared/
│       │       ├── PriorityDot.tsx
│       │       ├── CategoryBadge.tsx
│       │       ├── AccountBadge.tsx     ← coloured dot + truncated email
│       │       └── EmptyState.tsx
│       │
│       ├── hooks/
│       │   ├── useEmails.ts
│       │   ├── useAccounts.ts           ← list accounts, active account
│       │   ├── useSettings.ts
│       │   ├── useBotStatus.ts
│       │   └── useAuth.ts
│       │
│       ├── store/
│       │   ├── authStore.ts             ← session state
│       │   └── accountStore.ts          ← active account, account list
│       │
│       ├── api/
│       │   ├── client.ts
│       │   ├── accounts.ts
│       │   ├── emails.ts
│       │   ├── settings.ts
│       │   ├── bot.ts
│       │   └── analytics.ts
│       │
│       └── types/
│           └── index.ts                 ← all shared TypeScript types
│
└── infra/
    ├── cloudbuild.yaml                  ← Cloud Build CI/CD pipeline
    ├── cloudrun.yaml                    ← Cloud Run service config
    └── scheduler.yaml                   ← Cloud Scheduler job config
```

---

## Environment Variables

**Local development:** use a `.env` file. Never commit it.  
**Production (Cloud Run):** all secrets live in GCP Secret Manager. `config.py` pulls them at startup using the `google-cloud-secret-manager` client. Cloud Run's service account is granted `secretmanager.secretAccessor` role — no API keys in environment variables in prod.

```env
# ─── App ─────────────────────────────────────────
APP_SECRET_KEY=<generate: openssl rand -hex 32>
APP_ENV=development                    # development | production
ALLOWED_ORIGINS=http://localhost:5173

# ─── GCP ─────────────────────────────────────────
GCP_PROJECT_ID=<your GCP project id>
# In production, Cloud Run uses the service account identity automatically.
# In local dev, point to a service account key file:
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json

# ─── Google OAuth2 ───────────────────────────────
GOOGLE_CLIENT_ID=<from Google Cloud Console>
GOOGLE_CLIENT_SECRET=<from Google Cloud Console — store in Secret Manager in prod>
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback

# ─── Token Encryption ────────────────────────────
# Generate: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Store in Secret Manager in prod, named: scout-token-encryption-key
TOKEN_ENCRYPTION_KEY=<fernet key>

# ─── Gemini AI ───────────────────────────────────
GEMINI_API_KEY=<from Google AI Studio — store in Secret Manager in prod>
GEMINI_MODEL=gemini-1.5-flash          # fast and cheap for classification

# ─── Telegram ────────────────────────────────────
# Stored per-user in Firestore settings doc. These are only fallback defaults for local dev.
TELEGRAM_BOT_TOKEN=<optional>
TELEGRAM_CHAT_ID=<optional>

# ─── Rate Limiting ───────────────────────────────
RATE_LIMIT_DEFAULT=60/minute
RATE_LIMIT_AUTH=10/minute
RATE_LIMIT_SCAN=5/minute

# ─── Cloud Scheduler ─────────────────────────────
# Cloud Scheduler calls POST /bot/scan-all on a cron schedule.
# This header is set on the Cloud Scheduler job and validated in the endpoint
# to ensure only Cloud Scheduler (not random internet) can trigger scans.
CLOUD_SCHEDULER_SECRET=<generate: openssl rand -hex 24>
```

### Secret Manager setup (production)

Create these secrets in GCP Secret Manager before deploying:
```
scout-app-secret-key
scout-google-client-secret
scout-token-encryption-key
scout-gemini-api-key
scout-cloud-scheduler-secret
```

In `config.py`, load from Secret Manager when `APP_ENV=production`:
```python
from google.cloud import secretmanager

def get_secret(name: str) -> str:
    client = secretmanager.SecretManagerServiceClient()
    path = f"projects/{GCP_PROJECT_ID}/secrets/{name}/versions/latest"
    return client.access_secret_version(name=path).payload.data.decode()
```

---

## Security Implementation

This is the most important section. Every measure below must be implemented.

### 1. Authentication & Session Security

**Session tokens (JWT):**
- On successful OAuth callback, issue a signed JWT using `python-jose`
- Algorithm: `HS256`, signed with `APP_SECRET_KEY`
- Payload: `{ sub: "user", iat: <issued_at>, exp: <issued_at + 24h> }`
- Store in an `HttpOnly`, `Secure`, `SameSite=Strict` cookie — never in `localStorage`
- Frontend never sees or handles the raw token

**Token refresh:**
- Check JWT expiry on every request in the `get_current_user` dependency
- If within 30 minutes of expiry, issue a new cookie in the response headers automatically

**Google OAuth token storage:**
- Never store the raw Google access/refresh token as plaintext in the DB
- Encrypt using Fernet symmetric encryption (`cryptography` library) with `TOKEN_ENCRYPTION_KEY`
- Decrypt only in memory, in the Gmail service, never log it

```python
# services/token_crypto.py
from cryptography.fernet import Fernet
from config import settings

fernet = Fernet(settings.TOKEN_ENCRYPTION_KEY.encode())

def encrypt_token(token_json: str) -> str:
    return fernet.encrypt(token_json.encode()).decode()

def decrypt_token(encrypted: str) -> str:
    return fernet.decrypt(encrypted.encode()).decode()
```

**CSRF protection:**
- For any state-mutating endpoint (`POST`, `PATCH`, `DELETE`), validate the `Origin` header matches `ALLOWED_ORIGINS`
- Add a CSRF token to the JWT payload and validate it on forms

### 2. Rate Limiting

Use `slowapi` (wraps `limits` library) on FastAPI. Apply limits per-route with different tiers.

```python
# dependencies.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
```

**Rate limit tiers by route:**

| Route | Limit | Reason |
|---|---|---|
| `POST /auth/login` | 10/minute | Prevent OAuth abuse |
| `GET /auth/callback` | 10/minute | Prevent callback flooding |
| `GET /emails` | 60/minute | Normal browsing |
| `GET /emails/{id}` | 60/minute | Normal browsing |
| `POST /emails/{id}/rescout` | 10/minute | Calls Gemini API |
| `POST /bot/scan` | 5/minute | Calls Gmail + Gemini |
| `GET /bot/status` | 30/minute | Polling endpoint |
| `POST /settings/telegram/test` | 3/minute | Calls Telegram API |
| `GET /analytics/*` | 30/minute | DB-heavy queries |
| All others | 60/minute | Default |

**Rate limit headers:** Always return `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset` in responses so the frontend can handle 429s gracefully.

**Frontend handling:** When Axios receives a `429`, show a toast: "Too many requests — please wait a moment" and disable the triggering button for the retry-after duration.

### 3. Input Validation

- All request bodies validated by Pydantic v2 schemas — reject anything that doesn't match
- String fields: set `max_length` on every field (subject ≤ 500, rule value ≤ 200, etc.)
- Enum fields: use Python `Enum` types, never accept arbitrary strings for category/sort/etc.
- Email addresses: validate with Pydantic's `EmailStr` type
- Score values: `Field(ge=0, le=100)` — reject out-of-range integers
- SQL injection: impossible with SQLAlchemy ORM — never use raw string queries
- Query parameters: validate page size `Field(ge=1, le=100)` to prevent massive DB reads

```python
# schemas/rule.py example
from pydantic import BaseModel, Field
from enum import Enum

class ConditionType(str, Enum):
    sender_contains = "sender_contains"
    subject_contains = "subject_contains"
    body_contains = "body_contains"

class ActionType(str, Enum):
    override_category = "override_category"
    boost_score = "boost_score"
    reduce_score = "reduce_score"

class RuleCreate(BaseModel):
    condition: ConditionType
    value: str = Field(..., min_length=1, max_length=200, strip_whitespace=True)
    action: ActionType
    parameter: str | int = Field(...) 
    enabled: bool = True
```

### 4. Security Headers

Apply these via FastAPI middleware or Nginx — every response must include:

```python
# main.py middleware
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "frame-ancestors 'none';"
    )
    if app_env == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
```

### 5. CORS

Only allow the known frontend origin — never use `allow_origins=["*"]` in production.

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),  # from env
    allow_credentials=True,   # required for HttpOnly cookie auth
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)
```

### 6. Secrets Management

- All secrets live in `.env` — loaded via `pydantic-settings`
- `pydantic-settings` marks fields as `SecretStr` where possible so they don't appear in logs or `__repr__`
- Never log request bodies on auth endpoints
- Log sanitization: strip any field named `token`, `secret`, `key`, `password` in log output

```python
# config.py
from pydantic_settings import BaseSettings
from pydantic import SecretStr

class Settings(BaseSettings):
    app_secret_key: SecretStr
    google_client_secret: SecretStr
    token_encryption_key: SecretStr
    gemini_api_key: SecretStr
    telegram_bot_token: SecretStr | None = None
    ...

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```

### 7. Dependency: Single-User Guard

Since this is a single-user app, add a hard guard in the `get_current_user` dependency that returns `403` if more than one user row ever exists in the DB (prevents accidental multi-tenancy bugs).

### 8. Logging

Use `loguru` for structured logging. Rules:
- Log every scan start/end with email counts
- Log every Telegram alert sent (not the content, just the message ID)
- Log all `4xx` and `5xx` errors with request path + status code
- NEVER log: OAuth tokens, Gemini API keys, email body content, Telegram tokens
- Log rotation: 10MB per file, keep last 5 files, compress old ones

```python
from loguru import logger

logger.add(
    "logs/app.log",
    rotation="10 MB",
    retention=5,
    compression="zip",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {module}:{function} | {message}",
    filter=lambda record: "token" not in record["message"].lower()
)
```

### 9. External API Safety

**Gmail API:**
- Request only the minimum OAuth scopes needed (listed below)
- Validate that the email returned by the API matches the stored email in settings before processing — prevents confused deputy attacks if tokens get mixed up

**Gemini API:**
- Wrap all calls in try/except — a Gemini outage must not crash the scan pipeline
- Set a per-call timeout of 30 seconds
- Limit body text sent to Gemini to first 500 characters to prevent prompt injection via malicious email content
- Sanitize email content before sending to Gemini: strip HTML tags, normalize whitespace

**Telegram API:**
- Validate bot token format before saving (must match `\d+:[A-Za-z0-9_-]{35}`)
- Truncate alert message to 4096 chars (Telegram's limit)
- Use `parse_mode=None` (plain text only) — never render HTML from email content in alerts

**Scout Telegram alert format:**
```
👀 Scout found something urgent

From: boss@company.com
Subject: Budget approval needed TODAY
Score: 92 / 100  ·  Work

→ https://mail.google.com/mail/u/0/#inbox/{thread_id}
```

---

## Data Models (Firestore)

Firestore is a document database. There are no tables — data lives in **collections** of **documents**. No migrations needed; just write to a path and Firestore creates it.

All documents for a user are scoped under `users/{user_id}/`. Multi-account data is scoped under `users/{user_id}/accounts/{account_id}/`.

### Collection structure

```
users/
  {user_id}/                          ← one doc per Scout user (you)
    ├── settings                       ← global settings document (Telegram, etc.)
    └── accounts/
          {account_id}/               ← one doc per connected Gmail account
            ├── (account metadata)
            ├── emails/
            │     {gmail_message_id}  ← one doc per email
            ├── rules/
            │     {rule_id}           ← one doc per rule
            └── scan_logs/
                  {log_id}            ← one doc per scan run

```

---

### User document — `users/{user_id}`

```python
{
  "email": "you@gmail.com",           # the Scout login email (first connected account)
  "created_at": Timestamp,
  "last_login": Timestamp,
}
```

---

### Settings document — `users/{user_id}/settings`

Singleton document (always at this fixed path).

```python
{
  "telegram_token_encrypted": str,    # Fernet-encrypted
  "telegram_chat_id": str,
  "alerts_enabled": bool,             # default False
  "alert_threshold": int,             # default 85
  "updated_at": Timestamp,
}
```

---

### Account document — `users/{user_id}/accounts/{account_id}`

One document per connected Gmail. `account_id` is generated by Scout (UUID4) — not the Gmail address itself, so the same address can be reconnected after disconnect without ID collision.

```python
{
  "account_id": str,                  # UUID4
  "gmail_email": str,                 # the Gmail address
  "gmail_token_encrypted": str,       # Fernet-encrypted OAuth token JSON
  "display_name": str,                # editable label e.g. "Work" or "Personal"
  "color": str,                       # hex color for account badge in UI e.g. "#FF5C2E"
  "scan_interval_min": int,           # default 5 — per-account schedule
  "paused": bool,                     # default False
  "connected_at": Timestamp,
  "last_scanned_at": Timestamp | None,
  "label_prefix": str,                # default "Scout" → labels like "Scout/Work"
}
```

---

### Email document — `users/{user_id}/accounts/{account_id}/emails/{gmail_message_id}`

`gmail_message_id` is the ID from the Gmail API — used as the document ID so deduplication is a simple Firestore `get()` (exists = skip).

```python
{
  "id": str,                          # Gmail message ID (same as document ID)
  "thread_id": str,
  "subject": str,
  "sender_name": str,
  "sender_email": str,
  "received_at": Timestamp,
  "snippet": str,                     # Gmail's auto-snippet, max 500 chars
  "body_preview": str,                # first 500 chars of decoded plain-text body
  "category": str,                    # work | finance | social | promo | spam | urgent | other
  "priority_score": int,              # 0–100
  "tags": list[str],
  "ai_reasoning": str,                # one sentence from Gemini
  "labels_applied": list[str],        # Gmail label names applied
  "is_read": bool,
  "alert_sent": bool,
  "processed_at": Timestamp,
}
```

---

### Rule document — `users/{user_id}/accounts/{account_id}/rules/{rule_id}`

Rules are per-account so work inbox rules don't bleed into personal inbox.

```python
{
  "rule_id": str,                     # UUID4, same as document ID
  "condition": str,                   # sender_contains | subject_contains | body_contains
  "value": str,                       # the string to match (max 200 chars)
  "action": str,                      # override_category | boost_score | reduce_score
  "parameter": str,                   # category name OR score delta as string e.g. "20"
  "order": int,                       # lower = applied first
  "enabled": bool,
  "created_at": Timestamp,
}
```

---

### ScanLog document — `users/{user_id}/accounts/{account_id}/scan_logs/{log_id}`

`log_id` is a UUID4 generated at scan start.

```python
{
  "log_id": str,
  "started_at": Timestamp,
  "ended_at": Timestamp | None,
  "emails_found": int,
  "emails_new": int,
  "emails_skipped": int,
  "alerts_sent": int,
  "errors": list[str],
  "trigger": str,                     # "scheduled" | "manual"
  "duration_seconds": float | None,
}
```

---

### Firestore helper pattern

Use a thin wrapper in `firestore.py` so the rest of the codebase doesn't construct paths manually:

```python
# firestore.py
from google.cloud import firestore

db = firestore.AsyncClient()

def user_ref(user_id: str):
    return db.collection("users").document(user_id)

def account_ref(user_id: str, account_id: str):
    return user_ref(user_id).collection("accounts").document(account_id)

def email_ref(user_id: str, account_id: str, message_id: str):
    return account_ref(user_id, account_id).collection("emails").document(message_id)

def rule_ref(user_id: str, account_id: str, rule_id: str):
    return account_ref(user_id, account_id).collection("rules").document(rule_id)

def log_ref(user_id: str, account_id: str, log_id: str):
    return account_ref(user_id, account_id).collection("scan_logs").document(log_id)
```

---

## API Endpoints

All endpoints require the session cookie (`get_current_user` dependency) except `/auth/*` and `POST /bot/scan-all`.

`{account_id}` in paths is always the Scout UUID, never the email address.

### Auth

```
GET  /auth/login                       → Redirect to Google OAuth2 consent screen
GET  /auth/callback                    → Handle callback, create/update user in Firestore,
                                         create first Account doc, set HttpOnly session cookie,
                                         redirect to /dashboard
POST /auth/logout                      → Clear session cookie (does NOT revoke Gmail token —
                                         user must disconnect individual accounts from Settings)
GET  /auth/me                          → Return { user_id, email, account_count }
```

### Accounts

```
GET    /accounts                       → List all connected accounts
       Returns: { account_id, gmail_email, display_name, color, paused,
                  last_scanned_at, scan_interval_min }[]

POST   /accounts/connect               → Initiate OAuth for a NEW additional account
                                         (different from /auth/login which is the first account)
GET    /accounts/connect/callback      → Callback for additional account OAuth
PATCH  /accounts/{account_id}          → Update { display_name?, color?, scan_interval_min?,
                                                   paused?, label_prefix? }
DELETE /accounts/{account_id}          → Disconnect account — revoke token, delete all
                                         emails/rules/logs for that account from Firestore
```

### Emails

```
GET    /accounts/{account_id}/emails   → List emails for one account
       Query params:
         category: all | work | finance | social | promo | spam | urgent | other
         sort: priority | received_at | sender
         order: desc | asc
         search: string (max 100 chars)
         page_size: int (default 25, max 100)
         cursor: Firestore pagination cursor (returned from previous response)
       Returns: { items: Email[], next_cursor: str | null }

GET    /emails                         → List emails across ALL accounts (merged view)
       Same query params as above, plus:
         account_id: filter to specific account
       Each item includes account_id + account color for the account badge

GET    /accounts/{account_id}/emails/{id}         → Single email
POST   /accounts/{account_id}/emails/{id}/rescout → Re-classify with Gemini + rules
PATCH  /accounts/{account_id}/emails/{id}         → Update { is_read?, category? }
```

### Bot

```
GET  /bot/status                       → Status for ALL accounts:
                                         [{ account_id, email, last_scanned_at,
                                            next_scan_at, paused }]
POST /bot/scan/{account_id}            → Manual scan for one account. 202 Accepted, async.
POST /bot/scan-all                     → Trigger scan for ALL active accounts.
                                         Called by Cloud Scheduler every 5 min.
                                         Validates X-Scout-Scheduler-Secret header.
POST /bot/pause/{account_id}           → Pause one account
POST /bot/resume/{account_id}          → Resume one account
```

### Rules

```
GET    /accounts/{account_id}/rules             → List rules ordered by `order`
POST   /accounts/{account_id}/rules             → Create rule
PATCH  /accounts/{account_id}/rules/{rule_id}   → Update rule
DELETE /accounts/{account_id}/rules/{rule_id}   → Delete rule
POST   /accounts/{account_id}/rules/reorder     → Body: { rule_ids: str[] }
```

### Settings (global — not per-account)

```
GET    /settings                       → Global settings (Telegram config etc.)
PATCH  /settings                       → Update settings
POST   /settings/telegram/test         → Send test Telegram message
```

### Logs

```
GET /accounts/{account_id}/logs        → Scan logs for one account
GET /logs                              → Logs across all accounts
    Query params: trigger, date_from, date_to, page_size, cursor
```

### Analytics

```
GET /accounts/{account_id}/analytics/summary
GET /accounts/{account_id}/analytics/volume
GET /accounts/{account_id}/analytics/senders
GET /accounts/{account_id}/analytics/distribution
GET /accounts/{account_id}/analytics/hours
GET /analytics/summary                 → Merged summary across all accounts
```

---

## Gmail OAuth2 Scopes

Request only these — principle of least privilege:

```python
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",   # read emails + labels
    "https://www.googleapis.com/auth/gmail.labels",     # create new labels
    "https://www.googleapis.com/auth/gmail.modify",     # apply labels, mark read
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",   # get the user's email address
]
```

Do NOT request `gmail.send` or full `gmail` scope.

---

## Gemini Classification

### Prompt Design

Send one batch API call per scan with all new emails. Never one call per email.

```python
SYSTEM_PROMPT = """
You are an email classification system. You will receive a JSON array of emails.
For each email, return a JSON array of classification objects.
You must return ONLY a valid JSON array — no explanation, no markdown, no preamble.

Categories:
- work: professional, business, from colleagues, clients, employers, job-related
- finance: banking, invoices, bills, payment confirmations, tax, insurance
- social: personal messages from friends or family, social network notifications about real interactions
- promo: newsletters, marketing, product announcements, promotional offers
- spam: unsolicited, suspicious, phishing attempts, lottery, unknown senders with odd domains
- urgent: anything requiring action within 24 hours, deadline-based, expiry warnings
- other: none of the above

Priority scoring (0–100):
- 85–100: Urgent. Deadlines, action required, expiring access, responses needed today.
- 60–84: Important. Work communications, financial alerts, messages from known contacts.
- 30–59: Normal. Order updates, reminders, informational messages.
- 0–29: Low value. Newsletters, promotions, social platform digests, spam.

For each email return:
{
  "id": "<same id from input>",
  "category": "<category>",
  "tags": ["<up to 2 tags from the category list>"],
  "priority": <integer 0–100>,
  "reasoning": "<one sentence, max 120 chars, explaining the score>"
}
"""

USER_PROMPT_TEMPLATE = """
Classify these emails:
{emails_json}
"""
```

### Sending the Request

```python
async def classify_emails(emails: list[dict]) -> list[dict]:
    """
    emails: list of { id, subject, sender_name, sender_email, snippet }
    Returns: list of classification results
    """
    import google.generativeai as genai
    import json, re

    # Sanitize input — strip any HTML, limit body length
    safe_emails = [
        {
            "id": e["id"],
            "subject": e["subject"][:300],
            "sender_name": e["sender_name"][:100],
            "sender_email": e["sender_email"][:320],
            "snippet": re.sub(r"<[^>]+>", "", e["snippet"] or "")[:300],
        }
        for e in emails
    ]

    genai.configure(api_key=settings.gemini_api_key.get_secret_value())
    model = genai.GenerativeModel(
        model_name=settings.gemini_model,
        system_instruction=SYSTEM_PROMPT,
    )

    response = await asyncio.wait_for(
        model.generate_content_async(
            USER_PROMPT_TEMPLATE.format(emails_json=json.dumps(safe_emails))
        ),
        timeout=30.0
    )

    # Parse and validate response
    text = response.text.strip()
    text = re.sub(r"^```json\s*|```$", "", text, flags=re.MULTILINE).strip()
    results = json.loads(text)

    # Validate each result
    valid = []
    for r in results:
        if not isinstance(r.get("priority"), int):
            r["priority"] = 30
        r["priority"] = max(0, min(100, r["priority"]))
        if r.get("category") not in VALID_CATEGORIES:
            r["category"] = "other"
        valid.append(r)

    return valid
```

---

## Scan Pipeline

Cloud Scheduler calls `POST /bot/scan-all` every 5 minutes. That endpoint loops through all non-paused accounts and calls `run_scan()` for each one concurrently.

```python
# services/scan.py
import asyncio, uuid
from datetime import datetime, timezone
from firestore import db, account_ref, email_ref, log_ref

async def run_scan_all():
    """Called by POST /bot/scan-all (Cloud Scheduler trigger)."""
    # Fetch all accounts across all users
    accounts = db.collection_group("accounts").where("paused", "==", False).stream()
    tasks = [run_scan(acc.reference.parent.parent.id, acc.id, "scheduled")
             async for acc in accounts]
    await asyncio.gather(*tasks, return_exceptions=True)

async def run_scan(user_id: str, account_id: str, trigger: str = "scheduled"):
    log_id = str(uuid.uuid4())
    log_data = {
        "log_id": log_id,
        "started_at": datetime.now(timezone.utc),
        "ended_at": None,
        "emails_found": 0,
        "emails_new": 0,
        "emails_skipped": 0,
        "alerts_sent": 0,
        "errors": [],
        "trigger": trigger,
        "duration_seconds": None,
    }
    log_doc = log_ref(user_id, account_id, log_id)
    await log_doc.set(log_data)

    try:
        # 1. Get account doc (decrypted token, label prefix)
        acc_doc = await account_ref(user_id, account_id).get()
        account = acc_doc.to_dict()

        # 2. Fetch last 20 emails from Gmail
        raw_emails = await gmail_service.fetch_recent_emails(account, max_results=20)
        log_data["emails_found"] = len(raw_emails)

        # 3. Deduplicate — check which message IDs already exist in Firestore
        new_emails = []
        for e in raw_emails:
            doc = await email_ref(user_id, account_id, e["id"]).get()
            if doc.exists:
                log_data["emails_skipped"] += 1
            else:
                new_emails.append(e)

        if not new_emails:
            return

        # 4. Classify all new emails in one Gemini call
        classifications = await classifier.classify_emails(new_emails)
        class_map = {c["id"]: c for c in classifications}

        # 5. Fetch rules for this account
        rules_stream = account_ref(user_id, account_id).collection("rules")\
            .where("enabled", "==", True).order_by("order").stream()
        rules = [r.to_dict() async for r in rules_stream]

        # 6. Process each email
        settings_doc = await db.collection("users").document(user_id)\
            .collection("settings").document("settings").get()
        settings = settings_doc.to_dict() or {}
        alerts_sent = 0

        for raw in new_emails:
            classification = class_map.get(raw["id"],
                {"category": "other", "priority": 30, "tags": [], "reasoning": ""})

            # Apply custom rules
            classification = rules_engine.apply(rules, raw, classification)

            # Save to Firestore
            email_data = {
                "id": raw["id"],
                "thread_id": raw["thread_id"],
                "subject": raw["subject"],
                "sender_name": raw["sender_name"],
                "sender_email": raw["sender_email"],
                "received_at": raw["received_at"],
                "snippet": raw["snippet"],
                "body_preview": raw.get("body_preview", ""),
                "category": classification["category"],
                "priority_score": classification["priority"],
                "tags": classification["tags"],
                "ai_reasoning": classification["reasoning"],
                "labels_applied": [],
                "is_read": raw["is_read"],
                "alert_sent": False,
                "processed_at": datetime.now(timezone.utc),
            }
            await email_ref(user_id, account_id, raw["id"]).set(email_data)

            # Apply Gmail label using account's label_prefix
            label_name = f"{account['label_prefix']}/{classification['category'].title()}"
            applied = await gmail_service.apply_label(account, raw["id"], label_name)
            if applied:
                await email_ref(user_id, account_id, raw["id"])\
                    .update({"labels_applied": [label_name]})

            # Send Telegram alert if above threshold
            threshold = settings.get("alert_threshold", 85)
            if (settings.get("alerts_enabled") and
                    classification["priority"] >= threshold):
                sent = await alerter.send_alert(settings, email_data, account)
                if sent:
                    await email_ref(user_id, account_id, raw["id"])\
                        .update({"alert_sent": True})
                    alerts_sent += 1

        log_data["emails_new"] = len(new_emails)
        log_data["alerts_sent"] = alerts_sent

        # Update account's last_scanned_at
        await account_ref(user_id, account_id).update(
            {"last_scanned_at": datetime.now(timezone.utc)})

    except Exception as e:
        logger.error(f"Scan failed [{user_id}/{account_id}]: {e}")
        log_data["errors"].append(str(e))
    finally:
        log_data["ended_at"] = datetime.now(timezone.utc)
        log_data["duration_seconds"] = (
            log_data["ended_at"] - log_data["started_at"]).total_seconds()
        await log_doc.update(log_data)
```

---

## Screens — Full Specification

### Screen 0: Landing Page

**Route:** `/` (unauthenticated only — redirect to `/dashboard` if already logged in)

**Purpose:** One goal — get the visitor to click "Connect Gmail and start".

**Layout:** Single scroll page. Sticky top bar. Three sections: Hero, How it works, Footer. No extra nav links.

**Top bar:**
- Left: "Scout" wordmark, 16px DM Sans weight 600
- Right: "Try Scout free" — accent fill button, square corners
- Background #F7F5F0, 1px bottom border, sticky on scroll

**Hero section (centered, 120px top padding):**
- Eyebrow: "Gmail automation that actually works" — 12px DM Sans uppercase letter-spaced, accent color
- Headline: "Your inbox, scouted." — 48px DM Sans weight 600, "scouted." in accent color
- Subheadline (max 480px): "Scout reads your inbox so you don't have to. It sorts, scores, and flags what actually needs your attention — every five minutes, automatically." — 16px DM Sans, secondary color
- CTA button: "Connect Gmail and start" — large, accent fill, full label, centered
- Below button: "Free forever. Read-only access. No email sent on your behalf." — 12px DM Mono, muted, centered
- Browser frame mockup below: 800px max-width, thin 1px border, showing simplified dashboard screenshot (realistic email subjects, priority dots, category badges, stats bar)

**How it works section (full-width, white background, 80px vertical padding):**
Section label: "HOW IT WORKS" — 11px DM Sans uppercase letter-spaced, muted, centered

Three equal columns, 48px gap:

01 / Connect once
"Link your Gmail in 30 seconds. Scout only asks for read access and the ability to add labels."

02 / Scout does the work
"Every five minutes, Scout fetches new emails, runs them through AI classification, and scores each one from 0 to 100."

03 / You see what matters
"High-priority emails surface to the top. Spam and newsletters stay buried. Urgent messages ping you on Telegram instantly."

No icons — large muted numerals are the visual anchor.

**Footer:**
- Left: "Scout" wordmark, muted
- Right: "Read-only Gmail access. Built for one inbox." — 12px DM Mono, muted
- No links, no social icons

---

### Screen 1: Login / Onboarding

**Route:** `/`  
**Redirect if authenticated:** → `/dashboard`

**Layout:**
- Centered card, max-width 420px
- "Scout" wordmark at top (no logo/icon)
- Headline: "Let's get your inbox sorted."
- Subline: "Scout connects to Gmail and starts working immediately. It only reads your emails — it never sends anything."
- "Connect Gmail" primary button → `GET /auth/login`
- Small note below button: "Read-only access. We never send email on your behalf."
- Link to privacy policy (can be a static `/privacy` page)

**After OAuth callback:**
- Backend sets session cookie, redirects to `/onboarding`
- Onboarding page shows Scout's checklist with personality copy:
  - ✅ Gmail connected (`your@email.com`) — "Scout found your inbox."
  - ⬜ Set Telegram alerts (optional) — expandable inline, not a separate page
  - ⬜ Add your first rule (optional) — expandable inline
  - "Start scouting →" button → `POST /bot/scan` + `POST /bot/resume` → redirect to `/dashboard`
  - Below button: "You can always add more in Settings."

---

### Screen 2: Dashboard

**Route:** `/dashboard`

**Layout:** Full-page. Left sidebar (nav) + main content area.

**Stats Bar (4 cards, top of main area):**
- Total scouted today / Urgent count (accent color) / Auto-labeled count / Spam + Promo count
- "Last scouted X minutes ago — Scan now" (inline link, not a button)
- If bot is paused → warning banner: "Scout is off duty. Resume to start scouting again."

**Filter Bar:**
- Category filters: All / Urgent / Work / Finance / Social / Promotions / Spam — plain text, active has accent underline
- Sort: Priority ↓ (default) / Newest / Sender A–Z
- Search input: debounced 300ms, placeholder "Search scout...", bottom border only
- "Scan now" accent button → `POST /bot/scan` (disabled if scan in progress, rate limited to 5/min)

**Email List (left column on wide screens, full width on narrow):**

Each row contains:
- Priority dot: red (≥85), amber (≥60), gray (<60)
- Sender avatar: initials in a colored circle (deterministic color from sender email hash)
- Sender name (bold) + time ago (right-aligned)
- Subject line (bold if unread, normal weight if read)
- Snippet (1 line, truncated with ellipsis)
- Category badge + Score pill (right side of row)
- Clicking a row marks it as selected and opens the detail panel

**Email Detail Panel (slide-in from right, or bottom drawer on mobile):**
- Subject (large, 18px)
- From / Date / Time (metadata row)
- Category badge + Score pill (inline)
- Body preview (first 500 chars, monospace-like font, scrollable)
- "Why this score?" accordion → expands to show `ai_reasoning` string
- Labels applied (shown as chips: e.g. "Bot/Work")
- Action buttons:
  - "Open in Gmail" → `https://mail.google.com/mail/u/0/#inbox/{thread_id}` (new tab)
  - "Mark as read" → `PATCH /emails/{id}` → `{ is_read: true }`
  - "Re-scout" → `POST /emails/{id}/rescout` (shows spinner, updates category + score)
  - "Override category" → inline dropdown to manually set category → `PATCH /emails/{id}`

---

### Screen 3: Settings

**Route:** `/settings`

Three tab sections: **Connection**, **Rules**, **Alerts & Schedule**

**Tab 1 — Connection:**
- Connected Gmail: `your@email.com` (green connected indicator)
- "Disconnect" button → `POST /auth/logout` → clear everything, redirect to `/`
- OAuth permissions granted (list the 3 scopes in plain English)

**Tab 2 — Classification Rules:**
- List of existing rules, each showing:
  - Drag handle (for reorder) + rule description in plain English ("If sender contains 'boss@work.com' → boost score by +20")
  - Enable/disable toggle
  - Edit button (inline expand) + Delete button (with confirmation)
- "Add rule" button → inline form:
  - Condition select: "Sender contains" / "Subject contains" / "Body contains"
  - Value text input (max 200 chars)
  - Action select: "Override category to" / "Boost score by" / "Reduce score by"
  - Parameter: category dropdown or number input (±1 to ±50)
  - "Save rule" → `POST /rules`
- Reordering via drag-and-drop → `POST /rules/reorder`
- Rules are shown with a preview: "Rules are applied after AI classification, in order. First matching rule wins for override actions."

**Tab 3 — Alerts & Schedule:**

Telegram section:
- Bot Token input (masked, type=password) — "How to get this" tooltip with instructions
- Chat ID input — "How to get this" tooltip
- Enable alerts toggle
- Priority threshold slider (0–100, default 85) — "Alert me when score is above [85]"
- "Test alert" button → `POST /settings/telegram/test` → shows success/failure inline

Schedule section:
- Scan interval dropdown: Every 5 min / 10 min / 15 min / 30 min / 1 hour
- "Pause bot" toggle with confirmation modal ("This will stop all automatic scanning")
- Next scheduled scan time (live countdown)

---

### Screen 4: Activity Log

**Route:** `/log`

**Stats row (top):**
- Total actions today / Emails processed / Alerts sent / Errors (red if >0)

**Filters:**
- Date range picker (default: today)
- Type filter: All / Fetched / Labeled / Alert Sent / Error / Skipped
- Export as CSV button → client-side export of visible log data

**Log table (not a card list — a proper table):**

| Time | Type | Email | Result |
|---|---|---|---|
| 14:32 | 📥 Fetched | "Budget review" from alex@co.com | Score: 92, Category: Urgent |
| 14:32 | 🏷️ Labeled | "Budget review" | Applied: Bot/Urgent |
| 14:32 | 🔔 Alert sent | "Budget review" | Telegram message sent |
| 14:27 | ⏭️ Skipped | 8 emails | Already processed |

Clicking a row where the email exists in DB navigates to that email in the dashboard.

---

### Screen 5: Analytics

**Route:** `/analytics`

Time range selector at top: Last 7 days / 30 days / 90 days

**Charts (use Recharts):**

1. **Email volume over time** — LineChart, one line, area fill below, X=date, Y=count
2. **Category breakdown** — PieChart / donut, one slice per category, legend on right
3. **Top 10 senders** — HorizontalBarChart, sorted by count, color-coded by avg priority
4. **Priority distribution** — BarChart, X = ranges (0-20, 21-40, 41-60, 61-80, 81-100), Y = count
5. **Email volume by hour** — BarChart, X = 0–23 hours, Y = count (shows your busiest hours)

Each chart in its own card with a title and a short description below.

---

## Sidebar Navigation

Always visible on desktop (240px fixed), hamburger on mobile.

Links (text only, no icons):
- Dashboard (`/dashboard`)
- Log (`/log`)
- Analytics (`/analytics`)
- Settings (`/settings`)

Active item: accent text (#FF5C2E) + accent-light pill background. No left border.

Bottom of sidebar (pinned):
- Scout status: 6px dot + text
  - Running: accent dot (#FF5C2E) + "Scouting every 5m" — 12px DM Mono, muted
  - Paused: muted dot + "Paused"
  - Error: red dot + "Something's wrong"
- Connected email address (12px DM Mono, truncated, muted)

---

## Error States & Empty States (Scout's Voice)

All copy must match Scout's personality — cheeky, helpful, never robotic.

| Situation | What to show |
|---|---|
| Gmail token expired / revoked | Full-page banner: "Scout lost access to Gmail. Reconnect to get back in the game." + reconnect button |
| Gemini API error during scan | Toast: "Scout hit a wall mid-classification. Emails saved, labels skipped. Retrying next run." |
| Telegram test fails | Inline error: "Couldn't reach Telegram. Double-check your token." |
| 429 rate limit hit | Toast: "Too many requests — Scout needs a breather. Try again in N seconds." |
| Network error | Toast: "Connection lost. Scout's trying again…" + retry link |
| No emails in current filter | "Nothing here. Scout checked." — centered, no illustration |
| First time, no emails scanned yet | "Scout hasn't been out yet. Hit scan to get started." + "Go scout →" button |
| Scan in progress | Inline text replacing the button: "Scouting your inbox..." — no spinner, just pulsing opacity |
| Scan complete | Toast: "Scout found 12 new emails. 2 need your attention." |
| Re-scout complete | Toast: "Re-scouted. Score updated." |
| Rule saved | Toast: "Rule added. Scout will use it on the next run." |
| Bot paused | Sidebar status: "Paused" + banner: "Scout is off duty. Resume to start scouting again." |

---

## Build Order

### Phase 1 — Backend Foundation
1. FastAPI app scaffolding (`main.py`, `config.py`, `firestore.py`)
2. Secret Manager loader in `config.py` (dev reads `.env`, prod reads Secret Manager)
3. Firestore helper functions (`firestore.py` — all `*_ref()` path helpers)
4. Gmail OAuth2 flow for first account (`/auth/login` → `/auth/callback` → session cookie + Account doc created)
5. Gmail service: fetch recent emails, decode body, get snippet
6. `GET /auth/me` and `GET /accounts` endpoints

### Phase 2 — Multi-Account
7. `POST /accounts/connect` + `GET /accounts/connect/callback` — add a second Gmail account
8. `PATCH /accounts/{id}` — update display name, color, interval, paused
9. `DELETE /accounts/{id}` — revoke token, delete all Firestore subcollections
10. Account switcher state in `accountStore.ts` (Zustand)

### Phase 3 — Classification Pipeline
11. Gemini classifier service — batch prompt, parse, validate
12. Rules engine — apply per-account rules on top of AI output
13. Scan pipeline `services/scan.py` — full loop for one account
14. `run_scan_all()` — concurrent scan across all accounts
15. `POST /bot/scan/{account_id}` — manual trigger (async background task)
16. `POST /bot/scan-all` — Cloud Scheduler endpoint (validates secret header)

### Phase 4 — Core API
17. `GET /accounts/{id}/emails` with filter, sort, search, Firestore cursor pagination
18. `GET /emails` — merged all-accounts view
19. `GET /accounts/{id}/emails/{id}` + `PATCH` + `POST /rescout`
20. `GET /bot/status` — all accounts status
21. Full CRUD for `/accounts/{id}/rules` + reorder
22. `GET /settings` + `PATCH /settings` + `POST /settings/telegram/test`
23. `GET /accounts/{id}/logs` + `GET /logs` (merged)

### Phase 5 — Frontend
24. Vite + React + Tailwind + shadcn setup
25. Axios client (`withCredentials: true`) + error interceptors
26. Landing page (`/`)
27. Auth flow (Login → OAuth → callback → onboarding checklist)
28. Layout: Sidebar + AccountSwitcher + routing
29. Dashboard: StatsBar + FilterBar + EmailList + EmailDetail (account badge on each row)
30. Settings: AccountList tab + RuleEditor (per selected account) + TelegramConfig + ScheduleConfig
31. Activity Log screen
32. Analytics screen + charts

### Phase 6 — Deployment
33. `backend/Dockerfile` — Python 3.12 slim, uvicorn, Cloud Run ready
34. `infra/cloudrun.yaml` — Cloud Run service config (min instances 0, max 2, 512MB memory)
35. `infra/scheduler.yaml` — Cloud Scheduler job (`*/5 * * * *` → `POST /bot/scan-all`)
36. `infra/cloudbuild.yaml` — CI/CD: test → build Docker image → push to Artifact Registry → deploy to Cloud Run
37. Frontend: `vite build` → `gsutil rsync` to Cloud Storage bucket → enable static hosting + CDN
38. Secret Manager: create all 5 secrets, grant Cloud Run service account `secretmanager.secretAccessor`

### Phase 7 — Polish & Security Audit
39. Security headers middleware
40. Rate limiting on all endpoints (slowapi)
41. Input validation audit (all Pydantic schemas)
42. `POST /bot/scan-all` secret header validation
43. Loguru logging with sanitization
44. Go through Testing Checklist line by line

---

## Testing Checklist

**Auth & accounts**
- [ ] OAuth flow works end-to-end for first account (login, callback, session cookie, Account doc created in Firestore)
- [ ] Second account can be connected without affecting first account's data
- [ ] Disconnecting an account deletes all its emails, rules, and logs from Firestore
- [ ] Session cookie is HttpOnly, Secure, SameSite=Strict
- [ ] OAuth token is Fernet-encrypted in Firestore, never stored plaintext

**Scan & classification**
- [ ] `POST /bot/scan-all` returns 403 without the correct `X-Scout-Scheduler-Secret` header
- [ ] Cloud Scheduler successfully triggers scan via that header
- [ ] Scan skips already-processed email IDs (Firestore get → exists check)
- [ ] Gemini prompt handles malformed JSON response gracefully, falls back to defaults
- [ ] Rules apply in correct order; score clamped 0–100 after all rules
- [ ] Labels use the account's `label_prefix`, not a hardcoded "Scout/"
- [ ] Two accounts scanned concurrently without data bleeding between them

**Security**
- [ ] Rate limiting returns 429 with correct headers after threshold
- [ ] Security headers present on all responses
- [ ] CORS blocks unknown origins
- [ ] All string inputs rejected over max_length
- [ ] In production, secrets come from Secret Manager, not environment variables

**Firestore**
- [ ] Firestore path helpers used everywhere — no hardcoded collection strings in routers
- [ ] Pagination cursor works correctly across pages
- [ ] Merged `/emails` across all accounts returns correct account_id on each item

**Deployment**
- [ ] Cloud Run container boots, `/health` returns 200
- [ ] Frontend served from Cloud Storage, not Cloud Run
- [ ] Cloud Scheduler job fires every 5 minutes and scan-all runs
- [ ] Secret Manager secrets accessible from Cloud Run at startup
- [ ] Telegram test alert fires successfully in production

---

## Common Gotchas

1. **Gmail token expiry:** Google access tokens expire in 1 hour. After decrypting the token from Firestore, build a `google.oauth2.credentials.Credentials` object with the refresh token. The client library auto-refreshes when you pass a `Request` object. After refresh, re-encrypt and write the updated token back to the Account doc immediately — if you don't, the next scan will try an expired token.

2. **Gmail label creation:** Labels must exist before they can be applied. On each scan, call `labels.list()` first, build a `{name: id}` cache, create any missing labels via `labels.create()`, then apply by ID. Cache this in memory per Cloud Run instance — creating the same label repeatedly wastes quota.

3. **Cloud Run scales to zero:** This is why APScheduler is gone. A Cloud Run instance that receives no traffic is shut down after a few minutes. Cloud Scheduler keeps calling the endpoint — each call may start a fresh instance. Never store in-memory state that needs to survive between scans (use Firestore for everything).

4. **Cloud Scheduler + secret validation:** Cloud Scheduler calls your endpoint from Google's infrastructure, not from a browser. It can't send a session cookie. Protect `POST /bot/scan-all` with a shared secret in the `X-Scout-Scheduler-Secret` header instead. Store the secret in Secret Manager and set it as a custom header on the Cloud Scheduler job config.

5. **Firestore pagination:** Firestore doesn't have SQL `OFFSET`. Use cursor-based pagination: `query.start_after(last_doc_snapshot)`. Return the last document's reference as `next_cursor` encoded as a string (e.g. base64 of the document path). On the next request, decode it and use `db.document(path).get()` to get the snapshot to pass to `start_after`.

6. **Concurrent account scans:** `asyncio.gather()` runs all account scans concurrently. Each scan is fully independent — they use different Firestore paths and different Gmail credentials. A failure in one account's scan should not fail others — wrap each in try/except inside the gather.

7. **Firestore subcollection delete:** Deleting a Firestore document does NOT delete its subcollections. When disconnecting an account, you must recursively delete all subcollection documents (`emails/`, `rules/`, `scan_logs/`) before deleting the account document itself. Use the Firebase Admin SDK's `recursive_delete()` or batch-delete in chunks of 500.

8. **Gemini response parsing:** Always strip markdown code fences before `json.loads()`. Gemini sometimes wraps JSON in ` ```json ` even when told not to. Use: `re.sub(r"```json|```", "", text).strip()`.

9. **CORS + cookies:** `allow_credentials=True` in CORS middleware requires the frontend Axios client to use `withCredentials: true`. Without this, the session cookie is never sent. Also: in production, `ALLOWED_ORIGINS` must be the exact Cloud Storage/CDN domain, not `*`.

10. **Email body decoding:** Gmail API returns body as base64url encoded. Decode with `base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")`. Some emails are multipart — walk the `parts` array, prefer the `text/plain` part, fall back to `text/html` and strip tags. Never pass raw HTML to Gemini.

---

## Mandates & Workflow

- **Contextual Precedence:** This file is foundational.
- **Progress Tracking:** You MUST maintain a `progress.md` file in the root directory. Update it after completing every checkpoint with the status of tasks, what was completed, and what is next.
- **Security:** Never log or commit secrets. Use Secret Manager in production.
- **Architecture:** Follow the Research -> Strategy -> Execution lifecycle.

---

## Checkpoints

This project is built in 21 focused checkpoints for free-tier Gemini CLI sessions. Each checkpoint is one session — small enough to stay within context limits, complete enough that something works at the end.

**How to start every checkpoint session:**
```
@GEMINI.md — I am on Checkpoint [N]: [name].
Files already completed: [list them].
Build only what is listed in this checkpoint. Do not move ahead.
```

**How to resume if a session cuts off:**
```
@GEMINI.md @[last file worked on] — Session cut off mid Checkpoint [N].
Here is what was completed: [list]. Continue from where it stopped.
```

---

### Checkpoint 1 — Project Skeleton

**Goal:** Repo exists, backend boots, Firestore connects, nothing crashes.

**Tasks:**
- Full folder structure from the Project Structure section
- `backend/main.py` — FastAPI app, `GET /health` returns `{ status: "ok", env: "development" }`
- `backend/config.py` — pydantic-settings that reads `.env` in dev; in prod calls Secret Manager for the 5 secrets listed in the Environment Variables section
- `backend/firestore.py` — `AsyncClient` init + all `*_ref()` path helper functions from the Data Models section
- `.env.example` — all variables from Environment Variables section, values blank
- `.gitignore` — `.env`, `__pycache__`, `*.db`, `node_modules`, `.venv`, `service-account-key.json`
- `requirements.txt` — all backend packages from Tech Stack section

**Done when:** `uvicorn main:app --reload` runs, `/health` returns 200, and a test Firestore write (`db.collection("test").document("ping").set({"ok": True})`) succeeds.

---

### Checkpoint 2 — Gmail OAuth2 (First Account)

**Goal:** Full OAuth login flow works, Account doc created in Firestore, token encrypted.

**Tasks:**
- `backend/services/token_crypto.py` — `encrypt_token(json_str)` and `decrypt_token(encrypted_str)` using Fernet + `TOKEN_ENCRYPTION_KEY`
- `backend/routers/auth.py`:
  - `GET /auth/login` — build Google OAuth2 URL (include all scopes from Gmail OAuth2 Scopes section), redirect
  - `GET /auth/callback` — exchange code for token, encrypt token, create User doc + Account doc + Settings doc in Firestore, set HttpOnly JWT session cookie, redirect to `/dashboard`
  - `POST /auth/logout` — clear cookie only (does not revoke token)
  - `GET /auth/me` — read User doc, return `{ user_id, email, account_count }`
- `backend/dependencies.py` — `get_current_user(request)`: validate JWT cookie, return `{ user_id }` or raise 401

**Done when:** Browser OAuth flow completes end-to-end. User doc, Account doc (with encrypted token), and Settings doc visible in Firestore console.

---

### Checkpoint 3 — Multi-Account Connect & Manage

**Goal:** Additional Gmail accounts can be connected, updated, and removed.

**Tasks:**
- `backend/routers/accounts.py`:
  - `GET /accounts` — stream all Account docs for `user_id`, return list
  - `POST /accounts/connect` — generate OAuth URL for a second account (same scopes), store `state` param in a short-lived Firestore doc to track which user is connecting
  - `GET /accounts/connect/callback` — same as auth callback but only creates Account doc (no new User doc), resolves `state` to find user_id
  - `PATCH /accounts/{account_id}` — update allowed fields with Pydantic validation
  - `DELETE /accounts/{account_id}` — revoke Gmail token, recursively delete all Firestore subcollections (`emails/`, `rules/`, `scan_logs/`), delete Account doc
- `backend/schemas/account.py` — AccountResponse, AccountUpdate schemas

**Done when:** Connect two Gmail accounts, see both in `GET /accounts`, disconnect one, confirm its Firestore subcollections are gone.

---

### Checkpoint 4 — Gmail Fetching Service

**Goal:** Can pull real emails from any connected account.

**Tasks:**
- `backend/services/gmail.py`:
  - `get_credentials(account: dict)` — decrypt token from account doc, build `Credentials`, auto-refresh if expired, re-encrypt and write refreshed token back to Firestore Account doc
  - `fetch_recent_emails(account, max_results=20)` — list inbox messages, fetch each, decode base64url body (prefer `text/plain`, strip HTML from `text/html` fallback), extract all fields matching the Email document schema
  - `apply_label(account, message_id, label_name)` — create label if missing (cache label IDs in memory), apply to message

**Done when:** A standalone test script prints 10 real emails from each connected account to the terminal, using the tokens stored in Firestore.

---

### Checkpoint 5 — Gemini Classifier

**Goal:** Batch email classification works reliably.

**Tasks:**
- `backend/services/classifier.py`:
  - `sanitize_email(raw)` — strip HTML, truncate all fields to safe lengths, strip characters that could manipulate the prompt
  - `classify_emails(emails)` — batch prompt from the Gemini Classification section, 30s timeout, strip code fences, parse JSON, validate every field (category enum check, priority clamp 0–100, default fallbacks)
- Unit tests in `backend/tests/test_classifier.py`: valid response, malformed JSON, empty list, priority out of range

**Done when:** `pytest tests/test_classifier.py` passes. Manually passing 5 real email snippets returns valid classifications.

---

### Checkpoint 6 — Rules Engine

**Goal:** Per-account custom rules correctly modify AI output.

**Tasks:**
- `backend/services/rules_engine.py`:
  - `apply(rules, raw_email, classification)` — iterate rules in order, case-insensitive match on condition field, apply action, clamp final priority 0–100, `override_category` stops further overrides but score adjustments keep accumulating
- Unit tests in `backend/tests/test_rules_engine.py`: no rules, single match, multiple boosts, override stops further overrides, out-of-range clamping, rules from two accounts don't mix

**Done when:** All unit tests pass.

---

### Checkpoint 7 — Scan Pipeline

**Goal:** One function call scouts one account end-to-end. Multi-account concurrent scan works.

**Tasks:**
- `backend/services/scan.py` — `run_scan(user_id, account_id, trigger)` and `run_scan_all()` exactly as in the Scan Pipeline section
- `backend/services/alerter.py` — `send_alert(settings, email_data, account)` — format Telegram message with Scout's voice copy, POST to Telegram API, return bool
- `backend/routers/bot.py`:
  - `POST /bot/scan/{account_id}` — background task, 202 Accepted
  - `POST /bot/scan-all` — validates `X-Scout-Scheduler-Secret` header, runs `run_scan_all()`, 202 Accepted
  - `GET /bot/status` — reads all Account docs, returns status array

**Done when:** `POST /bot/scan/{account_id}` runs, new emails appear in Firestore under the correct path, Gmail labels applied, Telegram alert fires for any email above threshold.

---

### Checkpoint 8 — Emails & Rules API

**Goal:** Frontend can query, filter, and update emails per account and merged.

**Tasks:**
- `backend/routers/emails.py` — all endpoints from the Emails section of API Endpoints
- Firestore cursor pagination implemented (base64-encode the doc path as cursor)
- `backend/routers/rules.py` — full CRUD + reorder for per-account rules
- `backend/schemas/email.py` + `backend/schemas/rule.py` — all Pydantic schemas with validation

**Done when:** All email and rule endpoints tested with curl. Pagination cursor works across pages. Merged `/emails` includes `account_id` field on each item.

---

### Checkpoint 9 — Settings, Logs & Analytics API

**Goal:** All remaining backend endpoints complete.

**Tasks:**
- `backend/routers/settings.py` — `GET/PATCH /settings`, `POST /settings/telegram/test`
- `backend/routers/logs.py` — per-account and merged log endpoints with cursor pagination
- `backend/routers/analytics.py` — all 5 analytics endpoints using Firestore aggregation queries. For volume/hours charts use `collection_group("emails")` filtered by `account_id` and date range
- `backend/schemas/scan_log.py` + `backend/schemas/settings.py`

**Done when:** Every endpoint in the API Endpoints section returns correct data. Telegram test returns `{ success: true }`.

---

### Checkpoint 10 — Security Middleware

**Goal:** All security measures from the Security Implementation section are active.

**Tasks:**
- Security headers middleware in `main.py` (all headers from Security Headers section)
- CORS middleware — `ALLOWED_ORIGINS` from env only, `allow_credentials=True`
- Rate limiting — `slowapi` applied to every route with tiers from Rate Limiting section
- `POST /bot/scan-all` secret header validation — constant-time comparison using `hmac.compare_digest`
- Loguru setup with log rotation and sanitization filter (strip `token`, `key`, `secret` from log output)

**Done when:** All security headers in browser devtools. `/bot/scan` returns 429 after 5 calls/min. `/bot/scan-all` returns 403 without correct header.

---

### Checkpoint 11 — Frontend Setup & Auth

**Goal:** React app boots, login works, protected routes work.

**Tasks:**
- Vite + React + TypeScript scaffold
- All frontend packages from Tech Stack section installed
- Tailwind + shadcn/ui init with Scout's design tokens (colors, fonts from design prompt)
- `src/types/index.ts` — TypeScript types for Account, Email, Rule, ScanLog, Settings, BotStatus
- `src/api/client.ts` — Axios with `baseURL`, `withCredentials: true`, 401 → redirect to `/`, 429 → toast
- `src/store/authStore.ts` + `src/store/accountStore.ts` — Zustand stores
- `src/pages/Landing.tsx` — full landing page from Screen 0 spec
- `src/pages/Login.tsx` — pre-connect + post-connect checklist states from Screen 1 spec
- `src/router.tsx` — protected route wrapper; `GET /auth/me` on mount to hydrate auth state

**Done when:** Landing page renders at `/`. Clicking "Connect Gmail" completes OAuth. Onboarding checklist appears. "Start scouting →" lands on `/dashboard`.

---

### Checkpoint 12 — Account Switcher & Layout

**Goal:** Sidebar works, account switcher works, all routes navigable.

**Tasks:**
- `src/components/layout/Layout.tsx` — sidebar + main area shell
- `src/components/layout/Sidebar.tsx` — nav links (text only, no icons), Scout status dot at bottom, active account email truncated
- `src/components/layout/AccountSwitcher.tsx` — dropdown above nav list showing all connected accounts with colored dots, "Add another account" option at bottom, selection updates `accountStore`
- `src/hooks/useAccounts.ts` — TanStack Query wrapping `GET /accounts`
- `src/hooks/useBotStatus.ts` — polls `GET /bot/status` every 30s

**Done when:** All nav links work. Switching account in the switcher updates `accountStore.activeAccountId`. Bot status dot reflects correct state.

---

### Checkpoint 13 — Dashboard Email List

**Goal:** Emails load for the active account with full filter/sort/search.

**Tasks:**
- `src/hooks/useEmails.ts` — TanStack Query wrapping `GET /accounts/{id}/emails` (or `/emails` for all-accounts view), passes filter/sort/search params, handles cursor pagination
- `src/components/dashboard/StatsBar.tsx` — 4 stats, "Last scouted X min ago — Scan now" inline link, paused banner
- `src/components/dashboard/FilterBar.tsx` — plain text category filters with accent underline on active, sort dropdown, search input (debounced 300ms, bottom border only), "Scan now" accent button
- `src/components/shared/AccountBadge.tsx` — colored dot + truncated email (shown in all-accounts view)
- `src/components/dashboard/EmailList.tsx` + `EmailRow.tsx` — all row fields from Screen 2 spec, account badge visible in all-accounts view, infinite scroll / "Load more" text link

**Done when:** Emails from active account load. Switching accounts in switcher reloads list. Filters, sort, search all work. All-accounts toggle shows merged view with account badge.

---

### Checkpoint 14 — Email Detail Panel

**Goal:** Clicking an email shows full details; all actions update Firestore via API.

**Tasks:**
- `src/components/dashboard/EmailDetail.tsx` — slide-in panel (shadcn Sheet), all fields from Screen 2 detail panel spec, "Why [score]?" accordion with Scout's voice label, action buttons
- All action buttons wired: Open in Gmail (new tab), Mark read (`PATCH`), Re-scout (`POST /rescout` → spinner → update score), Override category (inline select → `PATCH`)
- All mutations use TanStack Query `useMutation` and invalidate the email list query on success

**Done when:** Every button works. Re-scouting shows spinner, then updates displayed score and category without page reload.

---

### Checkpoint 15 — Settings Screen

**Goal:** All three settings tabs work end-to-end.

**Tasks:**
- `src/pages/Settings.tsx` — shadcn Tabs
- Tab 1 `src/components/settings/AccountList.tsx` — list all accounts with colored badges, display name edit, scan interval per account, pause toggle, disconnect button (with confirmation dialog), "Add another account" button → `POST /accounts/connect`
- Tab 2 `src/components/settings/RuleEditor.tsx` — per active account rules list, add/edit/delete/reorder (drag handle visible on hover), inline form expands on "Add rule +"
- Tab 3 `src/components/settings/TelegramConfig.tsx` + `ScheduleConfig.tsx` — all fields from Screen 3 Settings spec; test button shows inline "Sent." or error

**Done when:** Add a rule for the work account, trigger scan, confirm score adjusted. Telegram test fires. Disconnecting second account removes it from the switcher.

---

### Checkpoint 16 — Activity Log Screen

**Goal:** Every bot action is visible, filterable, and linked to its email.

**Tasks:**
- `src/hooks/useLogs.ts` — TanStack Query wrapping log endpoints with cursor pagination
- `src/pages/Log.tsx` — stats row, filter bar (date range + type filter + account filter), log table from Screen 4 spec, CSV export (client-side), clicking a row with known email ID navigates to dashboard with that email selected
- Account filter dropdown: "All accounts" (default) or select one — switches between `/logs` and `/accounts/{id}/logs`

**Done when:** After a scan, all fetched/labeled/alerted/skipped entries appear. Filtering by account works. CSV export downloads correctly.

---

### Checkpoint 17 — Analytics Screen

**Goal:** All 5 charts render with real data, per account or merged.

**Tasks:**
- `src/api/analytics.ts` — typed wrappers for all analytics endpoints
- `src/pages/Analytics.tsx` — time range pills (7d/30d/90d), account switcher filter, all 5 Recharts charts from Screen 5 spec (transparent bg, #FF5C2E primary series, DM Mono labels, flat tooltips), loading skeletons

**Done when:** All 5 charts render with real inbox data. Switching time range and account updates all charts.

---

### Checkpoint 18 — Error States, Empty States & Polish

**Goal:** Every failure mode shows Scout's voice copy. UI is responsive on mobile.

**Tasks:**
- All empty state copy from Error States section — no illustrations, just Scout's text + "Go scout →" button where relevant
- Gmail disconnected banner (401 from any endpoint → full-page prompt)
- 429 toast with retry countdown from `Retry-After` header
- Network error toast with retry button
- Scan-in-progress state (button text swaps to "Scouting your inbox..." with pulsing opacity — no spinner)
- Mobile responsive: sidebar → hamburger, detail panel → full-screen bottom drawer, stats bar → horizontal scroll
- All shadcn dialogs: focus trap, Escape closes, confirm before destructive actions

**Done when:** All error scenarios produce correct Scout copy. App is usable on a 375px wide viewport.

---

### Checkpoint 19 — Cloud Run Deployment

**Goal:** Backend runs on Cloud Run, accessible from the internet.

**Tasks:**
- `backend/Dockerfile` — Python 3.12 slim, install requirements, `CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]`
- `infra/cloudrun.yaml` — service config: min 0 instances, max 2, 512MB memory, 60s timeout, env vars for non-secret config
- Create all 5 secrets in GCP Secret Manager
- Grant Cloud Run service account `secretmanager.secretAccessor` + `datastore.user` (for Firestore) roles
- Deploy: `gcloud run deploy scout-api --source ./backend --region us-central1`
- Update `GOOGLE_REDIRECT_URI` in OAuth credentials to the Cloud Run URL
- Test: `GET https://{cloud-run-url}/health` returns 200

**Done when:** `/health` returns 200 from the Cloud Run URL. OAuth flow completes with the new redirect URI.

---

### Checkpoint 20 — Frontend Deployment + Cloud Scheduler

**Goal:** Frontend live on Cloud Storage. Scheduler triggers scans automatically.

**Tasks:**
- Update `VITE_API_BASE_URL` in frontend to Cloud Run URL
- `vite build` → upload `dist/` to Cloud Storage bucket with `gsutil rsync -r dist gs://scout-frontend`
- Enable static website hosting on bucket, set `index.html` as main page + 404 page
- Create Cloud CDN load balancer pointing to the bucket
- `infra/scheduler.yaml` — Cloud Scheduler job: `*/5 * * * *`, target URL `POST {cloud-run-url}/bot/scan-all`, add `X-Scout-Scheduler-Secret` header
- Deploy scheduler: `gcloud scheduler jobs create http scout-scan-all --schedule="*/5 * * * *" ...`
- Update `ALLOWED_ORIGINS` in Cloud Run to the CDN domain

**Done when:** Frontend loads from CDN URL. Cloud Scheduler fires, scan runs, emails appear in Firestore. Telegram alert triggers.

---

### Checkpoint 21 — CI/CD & Final Audit

**Goal:** Pushes to `main` auto-deploy. Every checklist item passes.

**Tasks:**
- `infra/cloudbuild.yaml` — on push to `main`: run pytest → build Docker image → push to Artifact Registry → deploy to Cloud Run → `vite build` + `gsutil rsync` for frontend
- Connect Cloud Build to GitHub repo in GCP console
- Go through every item in the Testing Checklist — fix anything that fails
- Confirm `.env` and `service-account-key.json` are in `.gitignore` and absent from git history
- Confirm no secrets hardcoded anywhere in source (`git grep` for key values)

**Done when:** Push a commit to `main`, Cloud Build pipeline runs green, changes appear live on the CDN URL within 3 minutes.

---

### Checkpoint 1 — Project Skeleton

**Goal:** Repo exists, backend boots, nothing crashes.

**Tasks:**
- Create the full folder structure from the Project Structure section
- `backend/main.py` — bare FastAPI app with a `GET /health` route returning `{ status: "ok" }`
- `backend/config.py` — pydantic-settings `Settings` class loading all variables from `.env`
- `backend/database.py` — SQLAlchemy async engine + `get_db` session dependency
- `.env.example` — all variable names from the Environment Variables section, values left blank
- `.gitignore` — ignore `.env`, `__pycache__`, `*.db`, `node_modules`, `.venv`
- `requirements.txt` — all backend packages from the Tech Stack section

**Done when:** `uvicorn main:app --reload` runs and `GET /health` returns 200.

---

### Checkpoint 2 — Database Models & Migrations

**Goal:** All 4 tables exist in SQLite with correct columns and indexes.

**Tasks:**
- `backend/models/email.py` — Email model with all columns, enums, and indexes from the Data Models section
- `backend/models/rule.py` — Rule model
- `backend/models/scan_log.py` — ScanLog model
- `backend/models/settings.py` — Settings model with singleton constraint (`id = 1`)
- `backend/schemas/` — matching Pydantic v2 schemas for each model (request + response shapes)
- Alembic init + `env.py` pointed at the async engine
- First migration generated and applied

**Done when:** `alembic upgrade head` runs clean and all 4 tables are visible in the SQLite file.

---

### Checkpoint 3 — Gmail OAuth2

**Goal:** Full OAuth login flow works, token stored encrypted in DB.

**Tasks:**
- `backend/services/token_crypto.py` — `encrypt_token()` and `decrypt_token()` using Fernet
- `backend/routers/auth.py`:
  - `GET /auth/login` — build Google OAuth2 authorization URL and redirect
  - `GET /auth/callback` — exchange code for token, encrypt it, save to Settings row, set HttpOnly session cookie
  - `POST /auth/logout` — revoke Google token, delete cookie
  - `GET /auth/me` — return `{ email, connected_since }` from Settings row
- `backend/dependencies.py` — `get_current_user` dependency: validate session cookie JWT, return user or raise 401

**Done when:** Full browser OAuth flow completes, encrypted token appears in DB, `/auth/me` returns the connected email.

---

### Checkpoint 4 — Gmail Fetching Service

**Goal:** Can pull real emails from Gmail inbox in code.

**Tasks:**
- `backend/services/gmail.py`:
  - `get_credentials()` — decrypt token from DB, build `google.oauth2.credentials.Credentials`, auto-refresh if expired, re-encrypt and save refreshed token
  - `fetch_recent_emails(max_results=20)` — list inbox messages, fetch each one, decode base64url body (prefer `text/plain`, fallback to strip HTML from `text/html`), extract subject/sender/date/snippet/thread_id/is_read
  - `apply_label(message_id, label_name)` — create label if it doesn't exist, apply it to the message, cache label IDs in memory

**Done when:** A standalone `python -c "from services.gmail import fetch_recent_emails; ..."` prints 10 real emails from your inbox to the terminal.

---

### Checkpoint 5 — Gemini Classifier

**Goal:** Can classify a batch of emails with one Gemini API call.

**Tasks:**
- `backend/services/classifier.py`:
  - `sanitize_email(raw)` — strip HTML tags, truncate fields to safe lengths (subject ≤ 300, snippet ≤ 300, sender ≤ 100), strip any characters that could manipulate the prompt
  - `classify_emails(emails: list[dict]) -> list[dict]` — build the batch prompt from the Gemini Classification section, call `genai.GenerativeModel.generate_content_async()` with 30s timeout, strip markdown fences from response, parse JSON, validate every field (clamp priority 0–100, check category is a valid enum, default to `other`/`30` on any missing field)

**Done when:** Passing 5 hardcoded fake email dicts returns a valid list of classification objects with correct shapes.

---

### Checkpoint 6 — Rules Engine

**Goal:** Custom rules correctly adjust AI classification output.

**Tasks:**
- `backend/services/rules_engine.py`:
  - `apply(rules: list[Rule], raw_email: dict, classification: dict) -> dict` — iterate rules in `order`, check condition against raw email fields (case-insensitive `in` check), apply action (`override_category`, `boost_score`, `reduce_score`), clamp final priority to 0–100, stop on first `override_category` match, continue accumulating score adjustments
- Unit tests in `backend/tests/test_rules_engine.py` covering: no rules, single match, multiple score boosts, override stops further overrides, out-of-range clamping

**Done when:** All unit tests pass with `pytest`.

---

### Checkpoint 7 — Scan Pipeline

**Goal:** One function call fetches, classifies, stores, labels, and alerts — end to end.

**Tasks:**
- `backend/services/alerter.py`:
  - `send_alert(email) -> bool` — format Telegram message (sender, subject, score, Gmail URL), POST to Telegram Bot API using httpx, return True on success, log failure without raising
- `backend/services/scan.py` — `run_scan(trigger, db)` exactly as specced in the Scan Pipeline section: fetch → filter seen → classify batch → apply rules → store emails → apply labels → send alerts → write ScanLog
- `backend/routers/bot.py`:
  - `POST /bot/scan` — call `run_scan` as a background task, return 202
  - `GET /bot/status` — return `{ running, last_scan, next_scan, paused }`

**Done when:** `POST /bot/scan` runs, new emails appear in the DB, labels appear in Gmail inbox, and a Telegram alert fires for any email above the threshold.

---

### Checkpoint 8 — Scheduler & Security Middleware

**Goal:** Bot runs automatically, all responses are secured.

**Tasks:**
- `backend/scheduler.py` — `AsyncIOScheduler`, `start_scheduler()` / `stop_scheduler()` functions, `reschedule(interval_minutes)` for when the user changes the interval in settings
- Wire scheduler into `main.py` `startup` / `shutdown` events
- `POST /bot/pause` and `POST /bot/resume` endpoints in `bot.py`
- Security headers middleware in `main.py` — all headers from the Security Headers section
- CORS middleware — origins from `ALLOWED_ORIGINS` env var only, `allow_credentials=True`
- Rate limiting — `slowapi` `Limiter` applied to every route with the tiers from the Rate Limiting section

**Done when:** Scheduler fires every 5 minutes (check logs), all security headers visible in browser devtools Network tab, `/bot/scan` returns 429 after 5 calls in a minute.

---

### Checkpoint 9 — Emails API

**Goal:** Frontend can query, filter, and update emails.

**Tasks:**
- `backend/routers/emails.py`:
  - `GET /emails` — filter by category, sort by priority/received_at/sender, search by sender_email or subject (case-insensitive `LIKE`), paginate (page + page_size, max 100)
  - `GET /emails/{id}` — single email or 404
  - `PATCH /emails/{id}` — update `is_read` and/or `category`, validate with Pydantic
  - `POST /emails/{id}/rescout` — re-fetch snippet from Gmail, run through classifier + rules, update DB record
- All endpoints protected by `get_current_user` dependency
- All string query params validated for max length

**Done when:** All 4 endpoints tested with curl/Postman returning correct filtered, sorted, paginated results.

---

### Checkpoint 10 — Rules, Settings, and Logs API

**Goal:** All remaining backend endpoints done.

**Tasks:**
- `backend/routers/rules.py` — `GET`, `POST`, `PATCH /{id}`, `DELETE /{id}`, `POST /reorder` (accepts `{ ids: list[int] }`, reassigns `order` field)
- `backend/routers/settings.py`:
  - `GET /settings` — return settings row, never include `gmail_token_encrypted`
  - `PATCH /settings` — update allowed fields only (telegram_token, chat_id, alerts_enabled, alert_threshold, scan_interval_min, bot_paused). If `scan_interval_min` changes, call `reschedule()`.
  - `POST /settings/telegram/test` — send a hardcoded test message to configured chat, return `{ success, error }`
- `backend/routers/logs.py` — `GET /logs` with trigger filter, date_from/date_to filter, pagination
- `backend/routers/analytics.py` — all 5 endpoints from the Analytics section using SQLAlchemy aggregation queries

**Done when:** Every endpoint in the API Endpoints section returns correct data with no 500 errors.

---

### Checkpoint 11 — Frontend Setup & Auth

**Goal:** React app boots, login works, protected routes work.

**Tasks:**
- Vite + React + TypeScript scaffold
- Install all frontend packages from Tech Stack section
- Tailwind + shadcn/ui init
- `src/types/index.ts` — TypeScript types for Email, Rule, ScanLog, Settings, BotStatus
- `src/api/client.ts` — Axios instance with `baseURL`, `withCredentials: true`, response interceptor that catches 401 and redirects to `/`, catches 429 and shows toast
- `src/store/authStore.ts` — Zustand store: `{ user, isAuthenticated, setUser, clearUser }`
- `src/pages/Login.tsx` — centered card, "Connect Gmail" button that calls `GET /auth/login`
- `src/router.tsx` — protected route wrapper that checks `isAuthenticated`, redirects to `/` if not
- `src/App.tsx` — router setup, call `GET /auth/me` on mount to hydrate auth state

**Done when:** Visiting `/dashboard` without being logged in redirects to `/`. Completing OAuth lands on `/dashboard` showing a blank layout with no errors.

---

### Checkpoint 12 — Dashboard Email List

**Goal:** Emails load, filter, sort, and search correctly.

**Tasks:**
- `src/components/layout/` — Sidebar (nav links + bot status dot + scan now button), Layout wrapper
- `src/hooks/useEmails.ts` — TanStack Query hook wrapping `GET /emails` with filter/sort/search params
- `src/hooks/useBotStatus.ts` — TanStack Query hook polling `GET /bot/status` every 30 seconds
- `src/components/dashboard/StatsBar.tsx` — 4 metric cards, last scan time, paused warning banner
- `src/components/dashboard/FilterBar.tsx` — category pills, sort dropdown, search input (debounced 300ms), scan now button
- `src/components/dashboard/EmailList.tsx` + `EmailRow.tsx` — full list as specced in the Dashboard section (priority dot, avatar, sender, subject, snippet, badge, score pill)
- `src/pages/Dashboard.tsx` — compose all components

**Done when:** Real emails from your inbox render in the list. Clicking category pills filters correctly. Sort changes order. Search filters by sender/subject.

---

### Checkpoint 13 — Email Detail Panel

**Goal:** Clicking an email shows full details and actions work.

**Tasks:**
- `src/components/dashboard/EmailDetail.tsx`:
  - Slide-in panel (right side on desktop, bottom drawer on mobile using shadcn Sheet)
  - Full subject, from, date, category badge, score pill
  - Body preview (scrollable, max height 200px)
  - "Why this score?" accordion showing `ai_reasoning`
  - Labels applied as chips
  - "Open in Gmail" → `https://mail.google.com/mail/u/0/#inbox/{thread_id}` new tab
  - "Mark as read" → `PATCH /emails/{id}` → `{ is_read: true }` → invalidate TanStack Query cache
  - "Re-scout" → `POST /emails/{id}/rescout` → spinner → update displayed score and category
  - "Override category" → shadcn Select dropdown → `PATCH /emails/{id}` → `{ category }`

**Done when:** Every action button works and the UI updates without a full page refresh.

---

### Checkpoint 14 — Settings Screen

**Goal:** User can configure rules, Telegram, and schedule from the UI.

**Tasks:**
- `src/pages/Settings.tsx` — shadcn Tabs wrapping 3 tab sections
- Tab 1 Connection: connected email display, disconnect button with confirmation dialog
- Tab 2 Rules (`src/components/settings/RuleEditor.tsx`):
  - List existing rules in order
  - Add rule inline form (condition select, value input, action select, parameter input)
  - Enable/disable toggle per rule
  - Delete with confirmation
  - Drag to reorder calling `POST /rules/reorder`
- Tab 3 (`src/components/settings/TelegramConfig.tsx` + `ScheduleConfig.tsx`):
  - Telegram token + chat ID inputs (masked), enable toggle, threshold slider, test button with inline result
  - Scan interval dropdown calling `PATCH /settings`
  - Pause/resume bot toggle with confirmation modal

**Done when:** Add a rule "subject contains invoice → boost +20", trigger a scan with an invoice email, confirm the score increased by 20.

---

### Checkpoint 15 — Activity Log Screen

**Goal:** Every bot action is visible and filterable.

**Tasks:**
- `src/hooks/useLogs.ts` — TanStack Query hook for `GET /logs` with filters
- `src/pages/Log.tsx`:
  - Stats row: total actions today, emails processed, alerts sent, error count (red if >0)
  - Filter bar: date range picker (shadcn DateRangePicker), type filter dropdown
  - Log table: time, action type with icon, email subject/sender, result
  - CSV export button — client-side, converts visible rows to CSV and triggers download
  - Clicking a row with a known email ID navigates to Dashboard with that email selected

**Done when:** After a scan, log entries appear for every fetched, labeled, and alerted email.

---

### Checkpoint 16 — Analytics Screen

**Goal:** All 5 charts render with real data.

**Tasks:**
- `src/api/analytics.ts` — typed API calls for all 5 analytics endpoints
- `src/pages/Analytics.tsx`:
  - Time range selector (7d / 30d / 90d) as pills — changes all charts simultaneously
  - Email volume line chart (Recharts LineChart + Area)
  - Category breakdown donut chart (Recharts PieChart)
  - Top senders horizontal bar chart (Recharts BarChart, layout="vertical")
  - Priority distribution bar chart
  - Emails by hour bar chart (X axis 0–23)
  - Each chart in a card with title and one-line description
  - Loading skeleton while data fetches

**Done when:** All 5 charts render correctly with real data from your inbox. Changing time range updates all charts.

---

### Checkpoint 17 — Error States & Polish

**Goal:** Every failure mode is handled gracefully, UI is responsive.

**Tasks:**
- Gmail disconnected banner — if `GET /auth/me` returns 401, show full-page reconnect prompt
- All empty states — no emails in filter, first time no scan, no logs yet, no rules yet
- All loading states — skeleton loaders on email list, stats bar, charts
- 429 toast — Axios interceptor shows "Too many requests — please wait" and disables triggering button temporarily using the `Retry-After` header value
- Network error toast with retry button
- Mobile responsive — sidebar collapses to hamburger, detail panel becomes full-screen bottom drawer, stats bar scrolls horizontally
- Confirm all shadcn dialogs are accessible (focus trap, Escape to close)

**Done when:** Disconnect from Gmail — banner appears. Pause the bot — warning shows. Hammer the scan button — 429 toast appears. Resize to mobile — layout adapts.

---

### Checkpoint 18 — Docker & Final Security Audit

**Goal:** Project runs in Docker, passes the full testing checklist.

**Tasks:**
- `backend/Dockerfile` — Python 3.12 slim, install requirements, run uvicorn
- `frontend/Dockerfile` — Node 20 alpine, build Vite, output to `/dist`
- `docker-compose.yml`:
  - `backend` service — mounts `.env`, exposes port 8000
  - `frontend` service — Nginx serving `/dist`, proxies `/api` to backend
  - `nginx.conf` — proxy pass, gzip, security headers at Nginx level too
- Go through every item in the Testing Checklist section and fix anything that fails
- Confirm `.env` is in `.gitignore` and no secrets are hardcoded anywhere in source

**Done when:** `docker-compose up --build` starts both services, the full app works at `http://localhost`, and every checklist item passes.
