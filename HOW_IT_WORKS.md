# Secure File Sharing System — How It Works

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Folder Structure](#2-folder-structure)
3. [How to Run](#3-how-to-run)
4. [Architecture](#4-architecture)
5. [Backend — How It Works](#5-backend--how-it-works)
6. [Frontend — How It Works](#6-frontend--how-it-works)
7. [Database — Tables & Relationships](#7-database--tables--relationships)
8. [Encryption — How Files Are Secured](#8-encryption--how-files-are-secured)
9. [Authentication — How Login Works](#9-authentication--how-login-works)
10. [API Endpoints](#10-api-endpoints)
11. [File Flow — Upload to Download](#11-file-flow--upload-to-download)
12. [File Sharing Flow](#12-file-sharing-flow)
13. [Configuration (.env)](#13-configuration-env)

---

## 1. Project Overview

A web application where users can:
- Register and log in securely
- Upload files that are **encrypted before being saved to disk**
- Download their own files (decrypted on the fly)
- Share files with other registered users
- View files shared with them

**Tech Stack:**

| Layer | Technology |
|-------|-----------|
| Frontend | Vue 3 + Vite + Axios |
| Backend | FastAPI (Python) + Uvicorn |
| Database | PostgreSQL + SQLAlchemy (async) |
| Encryption | AES-256-GCM (Python `cryptography` library) |
| Auth | JWT (JSON Web Tokens) via `python-jose` |
| Password hashing | bcrypt via `passlib` |

---

## 2. Folder Structure

```
File_sharing_sstem/
│
├── .env                          ← Environment config (DB credentials, secrets)
├── run.bat                       ← One-click launcher (Windows)
│
├── backend/
│   ├── main.py                   ← FastAPI app entry point
│   ├── init_db.py                ← Creates database tables
│   ├── requirements.txt          ← Python dependencies
│   └── app/
│       ├── core/
│       │   ├── config.py         ← Reads .env settings
│       │   └── security.py       ← JWT + password hashing
│       ├── db/
│       │   └── session.py        ← Database connection pool
│       ├── models/
│       │   ├── base.py           ← SQLAlchemy base class
│       │   ├── user.py           ← User table definition
│       │   └── file.py           ← Files + Shares table definitions
│       ├── schemas/
│       │   ├── user.py           ← Pydantic request/response shapes
│       │   └── share.py          ← Share request shape
│       ├── api/
│       │   ├── auth.py           ← /auth routes (register, login, me)
│       │   └── files.py          ← /files routes (upload, download, share)
│       └── services/
│           ├── encryption.py     ← AES-256-GCM encrypt/decrypt
│           └── file_service.py   ← Handles saving and reading files
│
├── frontend/
│   ├── index.html                ← HTML shell
│   ├── vite.config.js            ← Vite build config
│   └── src/
│       ├── main.js               ← Vue app entry point
│       ├── App.vue               ← Root component + page transitions
│       ├── style.css             ← Global styles + CSS variables
│       ├── router/
│       │   └── index.js          ← Page routes + auth guard
│       ├── store/
│       │   └── auth.js           ← Reactive auth state (token, user)
│       ├── api/
│       │   ├── client.js         ← Axios instance + interceptors
│       │   ├── auth.js           ← Auth API calls
│       │   └── files.js          ← File API calls
│       ├── views/
│       │   ├── Login.vue         ← Login page
│       │   ├── Register.vue      ← Register page
│       │   └── Dashboard.vue     ← Main app page
│       └── components/
│           ├── FileUpload.vue    ← Drag & drop upload zone
│           └── FileList.vue      ← File table with download/share
│
└── uploads/                      ← Encrypted file storage (auto-created)
```

---

## 3. How to Run

```
Double-click run.bat
```

It will automatically:
1. Check Python and Node.js are installed
2. Install Python packages (`pip install -r requirements.txt`)
3. Create the `uploads/` folder
4. Create database tables (`init_db.py`)
5. Open **Backend** in a new cyan window → `http://localhost:8000`
6. Open **Frontend** in a new purple window → `http://localhost:3000`
7. Show port status in the main window

**Default login:** `admin` / `admin`

---

## 4. Architecture

```
┌─────────────────────────────────────────────────┐
│              Browser (localhost:3000)            │
│                                                  │
│   Vue 3 App                                      │
│   ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│   │ Login /  │  │Dashboard │  │  FileUpload  │  │
│   │ Register │  │          │  │  FileList    │  │
│   └──────────┘  └──────────┘  └──────────────┘  │
│         │              │              │          │
│         └──────── Axios HTTP ─────────┘          │
└─────────────────────┬───────────────────────────┘
                      │  HTTP (localhost:8000)
┌─────────────────────▼───────────────────────────┐
│              FastAPI Backend                     │
│                                                  │
│  /auth/register   /auth/login   /auth/me         │
│  /files/upload    /files/       /files/download  │
│  /files/share     /files/shared                  │
│                                                  │
│  ┌────────────┐  ┌─────────────┐                 │
│  │ Auth Module│  │ File Service│                 │
│  │ JWT tokens │  │ Encrypt/    │                 │
│  │ bcrypt     │  │ Decrypt     │                 │
│  └─────┬──────┘  └──────┬──────┘                 │
└────────┼────────────────┼────────────────────────┘
         │                │
┌────────▼────────┐  ┌────▼──────────────┐
│  PostgreSQL DB  │  │  uploads/ folder  │
│  users table    │  │  (encrypted files)│
│  files table    │  └───────────────────┘
│  shares table   │
└─────────────────┘
```

---

## 5. Backend — How It Works

### Entry Point — `backend/main.py`

When the server starts it does two things:
1. **Creates the admin user** if it doesn't exist (reads `ADMIN_USERNAME` and `ADMIN_PASSWORD` from `.env`)
2. **Registers two routers** — `/auth` for login/register and `/files` for file operations

```python
@app.on_event("startup")
async def create_admin_user():
    # Checks DB → creates admin account if missing
```

### Config — `backend/app/core/config.py`

Reads all settings from `.env`:

| Setting | Default | Purpose |
|---------|---------|---------|
| `DATABASE_URL` | postgres://... | PostgreSQL connection string |
| `SECRET_KEY` | change-me | Signs JWT tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 30 | How long a login session lasts |
| `UPLOAD_DIR` | uploads | Where encrypted files are saved |
| `ADMIN_USERNAME` | admin | Auto-created admin username |
| `ADMIN_PASSWORD` | admin | Auto-created admin password |

### Database Session — `backend/app/db/session.py`

Creates an **async** connection pool to PostgreSQL using `asyncpg`. Every API request gets its own database session via FastAPI's dependency injection (`Depends(get_db)`).

### Auth — `backend/app/api/auth.py`

Three routes:
- `POST /auth/register` — creates a new user, stores bcrypt-hashed password
- `POST /auth/login` — verifies password, returns a JWT token
- `GET /auth/me` — returns current user info (requires token)

The `get_current_user` function is a **dependency** that decodes the JWT token from the `Authorization: Bearer <token>` header and looks up the user in the database. Every protected route uses it.

### Files — `backend/app/api/files.py`

Five routes, all require a valid JWT token:

| Method | Route | What it does |
|--------|-------|-------------|
| `POST` | `/files/upload` | Encrypts and saves the file |
| `GET` | `/files/` | Lists files owned by current user |
| `GET` | `/files/download/{id}` | Decrypts and streams the file |
| `POST` | `/files/share/{id}` | Shares a file with another user |
| `GET` | `/files/shared` | Lists files shared with current user |

---

## 6. Frontend — How It Works

### Entry Point — `src/main.js`

Creates the Vue app, attaches the router, mounts it to `<div id="app">` in `index.html`.

### Router — `src/router/index.js`

Three pages:

| Path | Component | Access |
|------|-----------|--------|
| `/login` | `Login.vue` | Public only |
| `/register` | `Register.vue` | Public only |
| `/` | `Dashboard.vue` | Requires login |

**Auth guard** — runs before every page change:
- If going to a protected page without a token → redirects to `/login`
- If going to login/register while already logged in → redirects to `/`

### Auth Store — `src/store/auth.js`

A reactive object that holds:
- `token` — the JWT string (persisted in `localStorage`)
- `user` — the logged-in user object
- `setToken()`, `setUser()`, `logout()` — methods to update state

Because it uses Vue's `reactive()`, any component that reads from it will automatically re-render when the token or user changes.

### API Client — `src/api/client.js`

An Axios instance with two interceptors:

**Request interceptor** — automatically adds the JWT token to every request:
```
Authorization: Bearer <token>
```

**Response interceptor** — if any request gets a `401 Unauthorized` back, it clears the token and redirects to `/login` automatically.

### Pages

**Login.vue** — Calls `authApi.login()`, stores the token, navigates to Dashboard.

**Register.vue** — Calls `authApi.register()`, shows success message, redirects to Login.

**Dashboard.vue** — On mount: fetches user info + file lists. Shows stats cards, upload zone, and file list tabs.

### Components

**FileUpload.vue** — Supports click-to-browse and drag-and-drop. On upload it calls `fileApi.upload()` which sends the file as `multipart/form-data`. Emits an `uploaded` event so Dashboard refreshes the file list.

**FileList.vue** — Renders each file with a colour-coded type badge. Download button calls `fileApi.download()` which gets the decrypted blob and triggers a browser download. Share button reveals an inline input to enter a username and calls `fileApi.share()`.

---

## 7. Database — Tables & Relationships

```
┌─────────────────┐         ┌──────────────────────┐
│     users       │         │        files         │
├─────────────────┤         ├──────────────────────┤
│ id  (PK)        │◄────────│ owner_id  (FK)       │
│ username        │         │ id  (PK)             │
│ hashed_password │         │ filename  (UUID)     │
│ role            │         │ original_name        │
└─────────────────┘         │ mimetype             │
         ▲                  │ size                 │
         │                  │ encrypted_key (hex)  │
         │                  │ nonce (hex)          │
         │                  │ tag (hex)            │
         │                  │ created_at           │
         │                  └──────────┬───────────┘
         │                             │
         │          ┌──────────────────┐
         │          │      shares      │
         │          ├──────────────────┤
         └──────────│ shared_with_id   │
                    │ file_id  (FK)    │
                    │ permission_level │
                    └──────────────────┘
```

- One **user** can own many **files**
- One **file** can be shared with many **users** via the **shares** table
- The `shares` table links a file to the user it was shared with

---

## 8. Encryption — How Files Are Secured

Every file is encrypted with **AES-256-GCM** — a symmetric encryption algorithm that provides both confidentiality (no one can read it) and integrity (no one can tamper with it).

### Upload (encrypt)

```
Original file bytes
        │
        ▼
Generate random 256-bit key   ← unique per file
Generate random 12-byte nonce ← unique per upload
        │
        ▼
AES-256-GCM encrypt(file, key, nonce)
        │
        ├── ciphertext  → saved to  uploads/<uuid>  (disk)
        ├── key (hex)   → saved to  files.encrypted_symmetric_key  (DB)
        ├── nonce (hex) → saved to  files.nonce  (DB)
        └── tag (hex)   → saved to  files.tag  (DB)
```

The **key, nonce, and tag** are stored in the database. The **encrypted file** is stored on disk. Neither is useful without the other.

### Download (decrypt)

```
Read ciphertext from  uploads/<uuid>
Read key, nonce, tag  from database
        │
        ▼
AES-256-GCM decrypt(ciphertext + tag, key, nonce)
        │
        ▼
Original file bytes → streamed back to browser
```

If anyone tampers with the file on disk, decryption fails because the GCM authentication tag won't match.

---

## 9. Authentication — How Login Works

### Registration

```
User submits username + password
        │
        ▼
bcrypt.hash(password)  → hashed_password
        │
        ▼
INSERT INTO users (username, hashed_password, role)
```

The plain password is **never stored** — only the bcrypt hash.

### Login

```
User submits username + password
        │
        ▼
SELECT user WHERE username = ?
        │
        ▼
bcrypt.verify(submitted_password, stored_hash)
        │
        ▼  (if match)
Create JWT token:
  { "sub": user_id, "exp": now + 30 minutes }
  Signed with SECRET_KEY using HS256
        │
        ▼
Return token to browser
```

### Every subsequent request

```
Browser sends:  Authorization: Bearer <jwt_token>
        │
        ▼
Backend decodes JWT → extracts user_id
        │
        ▼
SELECT user WHERE id = user_id
        │
        ▼
Attach user object to request → route handler runs
```

If the token is missing, expired, or tampered with → `401 Unauthorized`.

---

## 10. API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/` | No | Health check |
| `POST` | `/auth/register` | No | Create new account |
| `POST` | `/auth/login` | No | Login, get JWT token |
| `GET` | `/auth/me` | Yes | Get current user info |
| `POST` | `/files/upload` | Yes | Upload + encrypt a file |
| `GET` | `/files/` | Yes | List my files |
| `GET` | `/files/download/{id}` | Yes | Download + decrypt a file |
| `POST` | `/files/share/{id}` | Yes | Share file with a user |
| `GET` | `/files/shared` | Yes | List files shared with me |

Interactive API docs: **http://localhost:8000/docs**

---

## 11. File Flow — Upload to Download

### Upload

```
1. User picks a file in the browser
2. FileUpload.vue sends POST /files/upload  (multipart/form-data)
3. FastAPI receives the file bytes
4. file_service.save_file():
       a. Reads all bytes into memory
       b. Generates a random AES-256 key
       c. Encrypts bytes with AES-GCM → ciphertext + nonce + tag
       d. Saves ciphertext to  uploads/<uuid>
       e. Saves key/nonce/tag (hex) + metadata to  files  table
5. Returns { id, original_name, mimetype, size } to browser
6. FileList refreshes — new file appears
```

### Download

```
1. User clicks Download in FileList.vue
2. Browser sends GET /files/download/{id}  with JWT token
3. FastAPI checks: is this user the owner OR is it shared with them?
       → if neither → 403 Forbidden
4. file_service.get_file_content():
       a. Reads ciphertext from  uploads/<uuid>
       b. Reads key/nonce/tag from  files  table
       c. Decrypts → original bytes
5. Streams bytes back as  application/octet-stream
6. Browser saves the file with the original filename
```

---

## 12. File Sharing Flow

```
Owner clicks Share → types username → clicks Send
        │
        ▼
POST /files/share/{file_id}  { username: "bob", permission_level: "read" }
        │
        ▼
Backend checks:
  1. Does the file exist and belong to the current user?
  2. Does the target username exist?
  3. Is it already shared with them?
        │
        ▼  (all checks pass)
INSERT INTO shares (file_id, shared_with_id, permission_level)
        │
        ▼
Bob logs in → GET /files/shared → sees the file
Bob clicks Download → backend checks shares table → allows it
Bob receives the decrypted file
```

---

## 13. Configuration (.env)

Located at the project root. Loaded automatically by `config.py` on startup.

```env
# PostgreSQL connection
DATABASE_URL=postgresql+asyncpg://postgres:Dellforce10@localhost/secure_file_sharing

# JWT signing secret — change this in production!
SECRET_KEY=secret-key-for-jwt-tokens-change-me

# Token expiry
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Where encrypted files are stored (relative to project root)
UPLOAD_DIR=uploads

# Auto-created admin account on first startup
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin
```

To change the admin login, edit `ADMIN_USERNAME` and `ADMIN_PASSWORD`, then **delete the existing admin row** from the database and restart the server — it will recreate it automatically.
