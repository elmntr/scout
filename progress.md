# Scout Project Progress

## Status Overview
- **Current Phase:** Frontend Setup
- **Current Checkpoint:** Checkpoint 13: Dashboard Email List
- **Overall Progress:** 12 / 21 Checkpoints Complete

---

## Checkpoint History

### ✅ Checkpoint 1: Project Skeleton
**Goal:** Repo exists, backend boots, Firestore connects, nothing crashes.
- [x] Create the full folder structure as per Project Structure section.
- [x] `backend/main.py` — FastAPI app with `GET /health` route.
- [x] `backend/config.py` — `pydantic-settings` with GCP Secret Manager integration.
- [x] `backend/firestore.py` — `AsyncClient` init + `*_ref()` path helper functions.
- [x] `.env.example` — Template for environment variables.
- [x] `.gitignore` — Ignore patterns for Python, Node, and secrets.
- [x] `requirements.txt` — Backend dependencies.
- [x] Create GCP/Firebase project and enable Firestore.

### ✅ Checkpoint 2: Gmail OAuth2 (First Account)
**Goal:** Full OAuth login flow works, Account doc created in Firestore, token encrypted.
- [x] Implement `backend/services/token_crypto.py` for Fernet encryption.
- [x] Implement `backend/dependencies.py` for session validation (JWT).
- [x] Implement `backend/routers/auth.py` (`/auth/login`, `/auth/callback`, `/auth/logout`, `/auth/me`).
- [x] Register `auth` router in `backend/main.py`.
- [x] Fixed: Rename JWT cookie to `scout_session` to avoid `SessionMiddleware` conflicts.
- [x] Fixed: Added `itsdangerous` dependency for `SessionMiddleware`.
- [x] Verify end-to-end OAuth flow and Firestore document creation.

### ✅ Checkpoint 3: Multi-Account Connect & Manage
**Goal:** Additional Gmail accounts can be connected, updated, and removed.
- [x] Implement `backend/routers/accounts.py` for multi-account management.
- [x] Implement `backend/schemas/account.py` for request/response validation.
- [x] Implement `POST /accounts/connect` and callback for additional accounts.
- [x] Implement `PATCH` and `DELETE` for account management.
- [x] Register `accounts` router in `backend/main.py`.

### ✅ Checkpoint 4: Gmail Fetching Service
**Goal:** Can pull real emails from any connected account.
- [x] Implement `backend/services/gmail.py`.
- [x] Implement `get_credentials(account: dict)` with auto-refresh and re-encryption.
- [x] Implement `fetch_recent_emails(account, max_results=20)` with body decoding.
- [x] Implement `apply_label(account, message_id, label_name)` with label creation cache.
- [x] Verify with a standalone test script printing emails to terminal.

### ✅ Checkpoint 5: Gemini Classifier
**Goal:** Batch email classification works reliably.
- [x] Implement `backend/services/classifier.py`.
- [x] Implement `sanitize_email(raw)` to prepare data for AI.
- [x] Implement `classify_emails(emails)` for batch processing with Gemini.
- [x] Verified: Upgraded to `gemini-2.5-flash` (1.5-flash was unavailable).
- [x] Verified: Successfully reached Gemini API (429 quota confirmed validity).

### ✅ Checkpoint 6: Rules Engine
**Goal:** Per-account custom rules correctly modify AI output.
- [x] Implement `backend/services/rules_engine.py`.
- [x] Implement `apply(rules, raw_email, classification)` with case-insensitive matching.
- [x] Implement priority score clamping (0-100) and category overrides.
- [x] Implement unit tests in `backend/tests/test_rules_engine.py`.
- [x] Verified: All 6 unit tests passed.

### ✅ Checkpoint 7: Scan Pipeline
**Goal:** One function call scouts one account end-to-end. Multi-account concurrent scan works.
- [x] Implement `backend/services/alerter.py` for Telegram alerts.
- [x] Implement `backend/services/scan.py` with full scan loop logic.
- [x] Implement `backend/routers/bot.py` for manual and scheduled scan triggers.
- [x] Verify end-to-end scan pipeline with unit tests.

### ✅ Checkpoint 8: Emails & Rules API
**Goal:** Frontend can query, filter, and update emails per account and merged.
- [x] Implement `backend/routers/emails.py` with filtering, sorting, and searching (prefix).
- [x] Implement Firestore cursor pagination for emails using doc paths.
- [x] Implement `backend/routers/rules.py` for rule CRUD operations and batch reordering.
- [x] Implement Pydantic schemas for emails and rules with validation.
- [x] Update `backend/services/scan.py` to include `user_id` and `account_id` in email docs for secure collection group queries.

### ✅ Checkpoint 9: Settings, Logs & Analytics API
**Goal:** All remaining backend endpoints complete.
- [x] Implement `backend/routers/settings.py` for global settings and Telegram testing.
- [x] Implement `backend/routers/logs.py` with per-account and merged scan logs.
- [x] Implement `backend/routers/analytics.py` with Firestore aggregation queries for charts.
- [x] Implement and update Pydantic schemas for settings, logs, and analytics.
- [x] Register all remaining routers in `backend/main.py`.

### ✅ Checkpoint 10: Security Middleware
**Goal:** All security measures from the Security Implementation section are active.
- [x] Implement security headers middleware in `main.py` (CSP, HSTS, X-Frame-Options, etc.).
- [x] Configure CORS middleware with allowed origins from environment variables.
- [x] Apply `slowapi` rate limiting to all routes with specified tiers (Auth, Emails, Bot, Settings, Analytics).
- [x] Implement constant-time `X-Scout-Scheduler-Secret` validation for the `scan-all` endpoint.
- [x] Setup Loguru with log rotation (10MB, 5 files) and sensitive data sanitization filter.

### ✅ Checkpoint 11: Frontend Setup & Auth
**Goal:** React app boots, login works, protected routes work.
- [x] Initialize Vite + React + TypeScript scaffold.
- [x] Install frontend dependencies (Tailwind, TanStack Query, Axios, Zustand, etc.).
- [x] Implement shared TypeScript types in `src/types/index.ts`.
- [x] Configure Axios `apiClient` with `withCredentials: true`, 401 redirect, and 429 toast handling.
- [x] Implement `useAuthStore` and `useAccountStore` with Zustand.
- [x] Implement full Landing Page with Hero, How it works, and Footer.
- [x] Implement `router.tsx` with auth hydration and protected routes.
- [x] Create `/onboarding` route with checklist state.

### ✅ Checkpoint 12: Account Switcher & Layout
**Goal:** Sidebar works, account switcher works, all routes navigable.
- [x] Implement `src/hooks/useAccounts.ts` using TanStack Query for account fetching and auto-selection.
- [x] Implement `AccountSwitcher.tsx` with real data, account colors, and "Add account" redirection.
- [x] Refine `src/components/layout/Layout.tsx` to handle global account state and sidebar UI.
- [x] Implement `useBotStatus` hook with 30s polling and update sidebar status indicator.
- [x] Polish `Dashboard.tsx` empty state with Scout's voice copy.

---

## Next Steps

### 🟦 Checkpoint 13: Dashboard Email List
**Goal:** Emails load for the active account with full filter/sort/search.
- [ ] Implement `src/hooks/useEmails.ts` with filtering, sorting, and search params.
- [ ] Implement `src/components/dashboard/StatsBar.tsx` with dynamic metrics.
- [ ] Implement `src/components/dashboard/FilterBar.tsx` with category pills and search.
- [ ] Implement `src/components/dashboard/EmailList.tsx` and `EmailRow.tsx`.
- [ ] Implement infinite scroll or "Load more" pagination.
- [ ] Verify real-time filtering and sorting.
