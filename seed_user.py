"""
seed_user.py — Creates a default admin + demo user for development.
Run: python seed_user.py
"""
from database import SessionLocal, engine
import models
from auth_utils import hash_password

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

def seed():
    # Admin
    if not db.query(models.User).filter_by(username="admin").first():
        db.add(models.User(
            name="Admin User", username="admin", email="admin@inspireloop.dev",
            hashed_password=hash_password("admin1234"),
            is_admin=True, plan="pro"
        ))
        print("✅ Created admin / admin1234")
    else:
        print("ℹ️  admin already exists")

    # Demo user
    if not db.query(models.User).filter_by(username="demo").first():
        db.add(models.User(
            name="Demo Spark", username="demo", email="demo@inspireloop.dev",
            hashed_password=hash_password("demo1234"),
            is_admin=False, plan="free_trial",
            bio="Just a demo account exploring the loop! 🌀"
        ))
        print("✅ Created demo / demo1234")
    else:
        print("ℹ️  demo already exists")

    db.commit()
    db.close()

seed()
