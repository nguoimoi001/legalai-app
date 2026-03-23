from database import SessionLocal
from models import User

db = SessionLocal()
admin = db.query(User).filter(User.role == 'admin').first()
if admin:
    print(f"Admin email: {admin.email}")
else:
    print("No admin found")
    
# List all users
users = db.query(User).all()
print(f"\nTotal users: {len(users)}")
for u in users:
    print(f"  - {u.email} ({u.role})")
