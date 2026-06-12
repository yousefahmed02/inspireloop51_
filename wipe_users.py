"""
wipe_users.py — Deletes ALL users (and cascades to posts/comments/loops/likes).
Run: python wipe_users.py
"""
from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

confirm = input("⚠️  This will delete ALL users and their data. Type 'yes' to continue: ")
if confirm.strip().lower() == "yes":
    deleted = db.query(models.User).delete()
    db.commit()
    print(f"✅ Deleted {deleted} user(s) and all related data.")
else:
    print("Aborted.")
db.close()
