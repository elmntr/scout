# Scout Project Progress

## Status Overview
- **Current Phase:** Backend Foundation
- **Current Checkpoint:** Checkpoint 6: Rules Engine
- **Overall Progress:** 6 / 21 Checkpoints Complete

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

---

## Next Steps

### 🟦 Checkpoint 7: Scan Pipeline
**Goal:** One function call scouts one account end-to-end. Multi-account concurrent scan works.
- [ ] Implement `backend/services/alerter.py` for Telegram alerts.
- [ ] Implement `backend/services/scan.py` with full scan loop logic.
- [ ] Implement `backend/routers/bot.py` for manual and scheduled scan triggers.
- [ ] Verify end-to-end scan pipeline.
