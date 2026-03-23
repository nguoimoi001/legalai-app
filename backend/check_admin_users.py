"""Check admin users in database"""
from database import SessionLocal
from models import User

db = SessionLocal()

print("Admin users in database:")
users = db.query(User).filter(User.role == 'admin').all()

if not users:
    print("  No admin users found!")
    print("\nAll users:")
    all_users = db.query(User).all()
    for u in all_users:
        print(f"  - {u.email} (role: {u.role}, active: {u.is_active})")
else:
    for u in users:
        print(f"  - {u.email} (role: {u.role}, active: {u.is_active})")

db.close()
