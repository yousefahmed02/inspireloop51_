# 🌀 Inspire Loop — Full Stack

A social-creative platform where users launch **Sparks** (ideas/projects/offers)  
and collaborators **enter orbits** (Loops) to show their progress.

---

## 🗂 Project Structure

```
inspire-loop/
├── main.py                  ← FastAPI entry point — run this first
├── database.py              ← SQLite engine + session factory
├── models.py                ← SQLAlchemy ORM models
├── schemas.py               ← Pydantic request/response schemas
├── auth_utils.py            ← JWT creation + get_current_user dependency
├── auth_reset.py            ← Password-reset token helpers
├── requirements.txt
├── seed_user.py             ← Creates admin + demo user
├── wipe_users.py            ← Deletes all users (dev utility)
├── routers/
│   ├── auth.py              ← /auth/register  /auth/login  /auth/forgot-password  /auth/reset-password
│   ├── users.py             ← /users/me  (GET + PUT)
│   ├── posts.py             ← /posts  CRUD + like + comments
│   ├── loops.py             ← /posts/:id/loops  /loops/:id  (join, update, leave)
│   └── comments.py          ← /comments/:id  (edit, delete)
└── frontend/
    ├── index.html           ← Full SPA shell (auth, feed, all modals)
    ├── styles3.css          ← All styles
    ├── forget.html          ← Password reset flow
    ├── crystal.png          ← Logo (add your own)
    └── views/
        ├── home.html        ← Feed of posts
        ├── profile.html     ← Profile editor + avatar upload
        ├── settings.html    ← Background gradient + account info
        ├── discover.html
        ├── popular.html
        ├── discussions.html
        └── ideas.html
```

---

## 🚀 Quick Start

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the backend
```bash
python main.py

# or 
cd backend
uvicorn main:app --reload
```
### open another terminal and leave the backend running and split terminal and start the frontend

### 4. Serve the frontend
```bash
cd frontend
python -m http.server 5500
```
Open **http://localhost:5500**

---

The API runs at **http://127.0.0.1:8000**  
Interactive docs at **http://127.0.0.1:8000/docs**

### 3. Seed demo users (optional)
```bash
python seed_user.py
# Creates: admin / admin1234   and   demo / demo1234
```

## ✨ Feature Overview

### 🔐 Auth
- Register (3-step: account → plan → payment simulation)
- Login with JWT (stored in localStorage)
- Forgot password → reset token returned in dev mode
- Admin users redirect to admin.html

### 👤 Profile
- Upload avatar (base64, stored in DB)
- Edit display name and bio
- Stats: Sparks posted, Orbits joined, Likes received

### ⚡ Sparks (Posts)
- Create with type (Offer / Request / Project) + tags
- Edit and delete own posts
- Like/unlike
- Comments (add, edit, delete own)
- Share link to clipboard

### 🪐 Loops (Orbits) — the core feature
- Every new Spark starts as a **bare planet** (no orbits)
- Any logged-in user can **Enter Orbit** on any Spark
- Each orbit shows: title, progress bar (0–100%), status (active / paused / completed)
- Orbits appear as **animated rings** around the planet — ring speed reflects progress
- Users can update or leave their own orbit at any time
- One orbit per (user × post) pair enforced by the backend

### 🎨 Customisation
- Background gradient picker (saved to localStorage)
- Particles.js ambient background

---

## 🔌 API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | /auth/register | — | Create account |
| POST | /auth/login | — | Login → JWT |
| POST | /auth/forgot-password | — | Generate reset token |
| POST | /auth/reset-password | — | Reset with token |
| GET | /users/me | ✅ | Get own profile |
| PUT | /users/me | ✅ | Update name/bio/avatar |
| GET | /posts | — | List posts (+ ?search=) |
| POST | /posts | ✅ | Create Spark |
| PUT | /posts/{id} | ✅ | Edit Spark |
| DELETE | /posts/{id} | ✅ | Delete Spark |
| POST | /posts/{id}/like | ✅ | Toggle like |
| GET | /posts/{id}/comments | — | List comments |
| POST | /posts/{id}/comments | ✅ | Add comment |
| PUT | /comments/{id} | ✅ | Edit comment |
| DELETE | /comments/{id} | ✅ | Delete comment |
| GET | /posts/{id}/loops | — | List orbits on a Spark |
| POST | /posts/{id}/loops | ✅ | Join orbit |
| PUT | /loops/{id} | ✅ | Update own orbit |
| DELETE | /loops/{id} | ✅ | Leave orbit |
