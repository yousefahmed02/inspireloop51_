# migrate.py  — run once to add missing columns to the users table
import sqlite3, os

# Adjust this path if your .db file is named differently
DB_PATH = os.path.join(os.path.dirname(__file__), "inspire_loop.db")

MIGRATIONS = [
    "ALTER TABLE users ADD COLUMN location TEXT",
    "ALTER TABLE users ADD COLUMN social_links TEXT",
    "ALTER TABLE users ADD COLUMN skills TEXT",
    "ALTER TABLE users ADD COLUMN interests TEXT",
]

conn = sqlite3.connect(DB_PATH)
cur  = conn.cursor()

for sql in MIGRATIONS:
    try:
        cur.execute(sql)
        print(f"✓  {sql}")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print(f"⏭  already exists — skipping: {sql}")
        else:
            print(f"✗  {sql}  →  {e}")

conn.commit()
conn.close()
print("\nDone. Restart uvicorn now.")