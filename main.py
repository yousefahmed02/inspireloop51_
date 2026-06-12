"""
Inspire Loop — FastAPI backend
Run:  python main.py   OR   uvicorn main:app --reload --port 8000
Docs: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from database import engine
import models

# Create all tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Inspire Loop API",
    description="Backend for the Inspire Loop creative social platform.",
    version="3.1.0",
)

# ── CORS — allow all origins so the frontend (any port) can reach the API ──────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
from routers import auth, users, posts, loops, comments, notifications
from routers import collab_requests

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(loops.router)
app.include_router(comments.router)
app.include_router(notifications.router)
app.include_router(collab_requests.router)

# New routers for full-profile + notification delete features
try:
    from routers import notifications as notif_router
    # Replace old notifications router with the complete one
except ImportError:
    pass

try:
    from routers import users_public
    app.include_router(users_public.router)
except ImportError:
    pass

# Optional routers — only include if the files exist
try:
    from routers import projects
    app.include_router(projects.router)
except ImportError:
    pass

try:
    from routers import admin
    app.include_router(admin.router)
except ImportError:
    pass

# ── Admin SQL endpoint ─────────────────────────────────────────────────────────
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text as sa_text
from pydantic import BaseModel
from database import get_db
from auth_utils import get_current_user


class SQLQuery(BaseModel):
    query: str


@app.post("/admin/sql")
def run_sql(
    body: SQLQuery,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(403, "Admins only.")
    try:
        result = db.execute(sa_text(body.query))
        db.commit()
        try:
            rows = [dict(row._mapping) for row in result]
            cols = list(result.keys()) if hasattr(result, "keys") else []
            return {"columns": cols, "rows": rows, "rowcount": len(rows)}
        except Exception:
            return {"columns": [], "rows": [], "rowcount": result.rowcount}
    except Exception as exc:
        db.rollback()
        raise HTTPException(400, str(exc))


@app.get("/admin/stats")
def admin_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(403, "Admins only.")
    from sqlalchemy import func
    from datetime import datetime, timedelta

    now = datetime.utcnow()
    day_ago = now - timedelta(hours=24)

    def count(model):
        return db.query(func.count(model.id)).scalar() or 0

    def count_since(model, since):
        return db.query(func.count(model.id)).filter(model.created_at >= since).scalar() or 0

    recent_users = (
        db.query(models.User)
        .order_by(models.User.created_at.desc())
        .limit(10)
        .all()
    )
    recent_posts = (
        db.query(models.Post)
        .options(__import__("sqlalchemy.orm", fromlist=["joinedload"]).joinedload(models.Post.author))
        .order_by(models.Post.created_at.desc())
        .limit(10)
        .all()
    )

    return {
        "totals": {
            "users":    count(models.User),
            "posts":    count(models.Post),
            "loops":    count(models.Loop),
            "comments": count(models.Comment),
        },
        "last_24h": {
            "users":    count_since(models.User, day_ago),
            "posts":    count_since(models.Post, day_ago),
            "loops":    count_since(models.Loop, day_ago),
            "comments": count_since(models.Comment, day_ago),
        },
        "recent_users": [
            {
                "id": u.id, "username": u.username, "name": u.name,
                "is_admin": u.is_admin,
                "created_at": u.created_at.isoformat(),
            }
            for u in recent_users
        ],
        "recent_posts": [
            {
                "id": p.id,
                "text": p.text[:80] + "…" if len(p.text) > 80 else p.text,
                "author": p.author.username,
                "created_at": p.created_at.isoformat(),
            }
            for p in recent_posts
        ],
    }


# ── Serve frontend static files ────────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


@app.get("/health")
def health():
    return {"status": "ok", "version": "3.1.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
