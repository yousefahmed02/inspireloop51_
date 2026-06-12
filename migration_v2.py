"""
migration_v2.py — Run ONCE to add new features:
  - notifications table
  - loop_requests table
  - projects.visibility column
  - users.social_links column
  - users.followers / following counts (via follows table)

Usage:
    python migration_v2.py
"""
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "inspire_loop.db")

conn = sqlite3.connect(DB_PATH)
cur  = conn.cursor()

def col_exists(table, col):
    cur.execute(f'PRAGMA table_info("{table}")')
    return any(row[1] == col for row in cur.fetchall())

def table_exists(table):
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
    return cur.fetchone() is not None

changes = []

# ── users: social_links JSON column ──────────────────────────────────────────
if not col_exists("users", "social_links"):
    cur.execute("ALTER TABLE users ADD COLUMN social_links TEXT DEFAULT NULL")
    changes.append("users.social_links")

# ── projects: visibility column ───────────────────────────────────────────────
if table_exists("projects") and not col_exists("projects", "visibility"):
    cur.execute("ALTER TABLE projects ADD COLUMN visibility TEXT DEFAULT 'public' NOT NULL")
    changes.append("projects.visibility")

# ── loop_requests table ───────────────────────────────────────────────────────
if not table_exists("loop_requests"):
    cur.execute("""
        CREATE TABLE loop_requests (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id         INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
            requester_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title           TEXT    NOT NULL DEFAULT 'Working on it',
            loop_status     TEXT    NOT NULL DEFAULT 'active',
            progress        INTEGER NOT NULL DEFAULT 0,
            request_status  TEXT    NOT NULL DEFAULT 'pending',
            message         TEXT,
            created_at      DATETIME DEFAULT (datetime('now')),
            responded_at    DATETIME
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS ix_loop_req_post ON loop_requests(post_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS ix_loop_req_user ON loop_requests(requester_id)")
    changes.append("loop_requests table")

# ── notifications table ───────────────────────────────────────────────────────
if not table_exists("notifications"):
    cur.execute("""
        CREATE TABLE notifications (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            sender_id       INTEGER REFERENCES users(id) ON DELETE SET NULL,
            type            TEXT    NOT NULL,
            message         TEXT    NOT NULL,
            post_id         INTEGER REFERENCES posts(id) ON DELETE CASCADE,
            loop_request_id INTEGER REFERENCES loop_requests(id) ON DELETE CASCADE,
            is_read         INTEGER NOT NULL DEFAULT 0,
            created_at      DATETIME DEFAULT (datetime('now'))
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS ix_notif_user ON notifications(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS ix_notif_read ON notifications(user_id, is_read)")
    changes.append("notifications table")

# ── follows table (for follower/following counts on profile) ──────────────────
if not table_exists("follows"):
    cur.execute("""
        CREATE TABLE follows (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            follower_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            following_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at  DATETIME DEFAULT (datetime('now')),
            UNIQUE(follower_id, following_id)
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS ix_follows_follower ON follows(follower_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS ix_follows_following ON follows(following_id)")
    changes.append("follows table")

conn.commit()
conn.close()

if changes:
    print("✅ Migration complete. Changes applied:")
    for c in changes:
        print(f"   + {c}")
else:
    print("ℹ️  Nothing to migrate — all columns/tables already exist.")
