"""
create_admin.py — Run this ONCE to create the admin account.

Usage:
    python create_admin.py

Creates user:
    username : admin
    password : admin123
    is_admin : True

If a user named 'admin' already exists, it will update their
password and set is_admin = True instead of creating a duplicate.
"""
import sys
import os
from sqlalchemy import create_engine
from database import SessionLocal, engine
import models
from auth_utils import hash_password
# Get the directory where database.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Force the database file to be in the same folder as this file
# This will result in something like C:\IL_VERSIONS\version25\backend\inspireloop.db
DB_PATH = os.path.join(BASE_DIR, "inspireloop.db")

SQLALCHEMY_DATABASE_URL = r"sqlite:///C:\IL_VERSIONS\version26\backend\inspire_loop.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
ADMIN_NAME     = "Admin"
ADMIN_EMAIL    = "admin@inspireloop.local"


def main():
    # Ensure all tables exist
    models.Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        existing = db.query(models.User).filter(
            models.User.username == ADMIN_USERNAME
        ).first()

        if existing:
            print(f"⚠️  User '{ADMIN_USERNAME}' already exists — updating password and admin flag.")
            existing.hashed_password = hash_password(ADMIN_PASSWORD)
            existing.is_admin        = True
            existing.is_banned       = False
            db.commit()
            print(f"✅  Admin user updated successfully.")
        else:
            admin = models.User(
                username        = ADMIN_USERNAME,
                name            = ADMIN_NAME,
                email           = ADMIN_EMAIL,
                hashed_password = hash_password(ADMIN_PASSWORD),
                is_admin        = True,
                plan            = "pro",
            )
            db.add(admin)
            db.commit()
            print(f"✅  Admin user created successfully.")

        print(f"\n   Username : {ADMIN_USERNAME}")
        print(f"   Password : {ADMIN_PASSWORD}")
        print(f"   URL      : http://127.0.0.1:8000  → admin.html\n")

    except Exception as e:
        db.rollback()
        print(f"❌  Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
