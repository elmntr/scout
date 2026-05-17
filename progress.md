# Scout Project Progress

## Status Overview
- **Current Phase:** Backend Foundation
- **Current Checkpoint:** Checkpoint 2: Gmail OAuth2 (First Account)
- **Overall Progress:** 2 / 21 Checkpoints Complete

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

---

## Next Steps

### 🟦 Checkpoint 3: Multi-Account Connect & Manage
**Goal:** Additional Gmail accounts can be connected, updated, and removed.
- [ ] Implement `backend/routers/accounts.py` for multi-account management.
- [ ] Implement `backend/schemas/account.py` for request/response validation.
- [ ] Implement `POST /accounts/connect` and callback for additional accounts.
- [ ] Implement `PATCH` and `DELETE` for account management.
