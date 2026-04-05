---
title: ClassQuiz Installation
description: Self-hosted ClassQuiz server installation with Docker on Windows
---

# ClassQuiz Installation (server)

ClassQuiz is the interactive quiz web platform that integrates with micro:bits. This guide covers self-hosted installation on Windows using Docker.

!!! note
    This guide is for installing the **ClassQuiz server** (the web platform). For installing the **PC program** that connects the micro:bits with ClassQuiz, see [Microbit-ClassQuiz Installation](instalacion_microbit_classquiz.md).

---

## Prerequisites

| Requirement | Details |
|---|---|
| Windows | 10 or 11 |
| Docker Desktop | Installed and running |
| Git | Installed ([git-scm.com](https://git-scm.com)) |
| PowerShell | 5.1+ (included in Windows) |
| Gmail | Account with generated app password (see [SMTP guide](smtp_gmail.md)) |

---

## 1. Clone the repository

```powershell
cd "D:\Fundacion Sadosky"
git clone https://github.com/mawoka-myblock/ClassQuiz.git
cd ClassQuiz
git checkout -b fix/windows-docker-setup
```

---

## 2. Run the setup script

The `setup.ps1` script automates all necessary modifications:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
```

The script automatically performs:

1. Adds `asyncpg` to Pipfile and `psycopg2-binary` to Dockerfile
2. Updates Node.js from 19 to 22 in `frontend/Dockerfile`
3. Comments out the hardcoded `API_URL` in the frontend
4. Applies the JWT patch in `hooks.server.ts` (fixes 500 error on login)
5. Fixes CRLF → LF line endings in `start.sh` and `prestart.sh`
6. Creates the `uploads/` directory
7. Generates a unique 64-character `SECRET_KEY`
8. Configures `SECRET_KEY` in `docker-compose.yml` and `frontend/Dockerfile` (3 places)
9. Configures `ROOT_ADDRESS` as `http://localhost:8000`

!!! note
    The script will ask for your Gmail address and app password to configure SMTP. If you don't have one, use `SKIP_EMAIL_VERIFICATION=True` in `docker-compose.yml`.

---

## 3. Verify configuration

```powershell
.\verify.ps1
```

All checks should show ✅. If there is any ❌, review the indicated step.

---

## 4. Build and run

```powershell
# Clean previous installation (optional)
docker compose down -v
docker system prune -af

# Build (10-15 min first time)
docker compose build

# Start services
docker compose up -d
```

Wait ~60 seconds for all services to start.

---

## 5. Verify services

```powershell
docker compose ps
```

All should show **Up** status: `api`, `db`, `frontend`, `meilisearch`, `proxy`, `redis`, `worker`.

```powershell
docker compose logs api | Select-String "Application startup complete"
docker compose logs frontend | Select-String "Listening on"
```

---

## 6. First use

1. Open browser (incognito mode recommended): **http://localhost:8000**
2. Register a user (**Sign up**)
3. Verify email if enabled, or access directly if `SKIP_EMAIL_VERIFICATION=True`
4. Sign in — there should be no 500 error thanks to the JWT patch

---

## JWT patch — 500 error on login

The setup script automatically applies a critical patch in the frontend. If it needs to be applied manually, here are the details.

### Problem

On sign in, the frontend crashes with:

```
Error: Cannot read properties of null (reading 'payload')
```

### Cause

The backend generates JWT tokens and stores them in a cookie with the value `Bearer eyJhbG...`. Python's HTTP layer (`SimpleCookie`) adds literal double quotes when serializing the cookie value. When the frontend (SvelteKit/Node.js) reads the cookie, it receives `"Bearer eyJhbG..."` with the quotes included. The `jws` Node.js library cannot decode a token starting with `"`, returns `null`, and the code accesses `jwt.payload` without validating — causing the crash.

### Solution

In `frontend/src/hooks.server.ts`, find **line 15** (after the `if (!access_token)` guard):

```typescript
	const jwt = jws.decode(access_token.replace('Bearer ', ''));
```

Replace that line with this block:

```typescript
	// Fix: python-jose generates cookies with literal quotes that jws cannot handle
	let token_no_bearer = access_token.replace('Bearer ', '');
	if (token_no_bearer.startsWith('"') && token_no_bearer.endsWith('"')) {
		token_no_bearer = token_no_bearer.slice(1, -1);
	}
	const jwt = jws.decode(token_no_bearer);
```

Then, immediately **before** the line `if (Date.now() >= jwt.payload.exp * 1000)` (original line 17), add this validation:

```typescript
	if (!jwt || !jwt.payload) {
		console.warn('[ClassQuiz] Invalid JWT, clearing cookie');
		event.locals.email = null;
		event.cookies.delete('access_token', { path: '/' });
		return resolve(event);
	}
```

The rest of the file remains unchanged.

---

## Summary of modifications

| File | Change |
|---|---|
| `Pipfile` | Added `asyncpg = "*"` |
| `Dockerfile` | Added `pip install asyncpg psycopg2-binary` |
| `frontend/Dockerfile` | Node 19 → 22, API_URL commented out, SECRET_KEY ×2 |
| `hooks.server.ts` | JWT patch: quote cleanup in token |
| `docker-compose.yml` | SECRET_KEY, ROOT_ADDRESS, SMTP config |
| `start.sh`, `prestart.sh` | CRLF → LF conversion |
| `uploads/` | Directory created |

!!! danger "SECRET_KEY"
    The same SECRET_KEY must be in exactly 3 places: `docker-compose.yml`, `frontend/Dockerfile` (builder stage), `frontend/Dockerfile` (serve stage). If they do not match, login fails with a 500 error.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| Error 502/503 | Wait 60s more. The frontend takes time to start. |
| Error 500 on login | Verify that all 3 SECRET_KEYs match (`verify.ps1`). |
| ModuleNotFoundError | Rebuild: `docker compose build --no-cache` |
| Port 8000 occupied | Change the port in `docker-compose.yml` (proxy → ports). |
| Email not arriving | Verify SMTP credentials or use `SKIP_EMAIL_VERIFICATION=True`. |
