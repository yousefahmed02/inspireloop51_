# migrate_add_is_banned.py
import sqlite3
import os

DB_PATH = r"C:\IL_VERSIONS\version26\backend\inspire_loop.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE users ADD COLUMN is_banned BOOLEAN DEFAULT 0 NOT NULL")
    conn.commit()
    print("✅ Column 'is_banned' added successfully.")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("ℹ️  Column 'is_banned' already exists — nothing to do.")
    else:
        raise
finally:
    conn.close()