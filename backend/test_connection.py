import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

# Test với các password phổ biến
passwords_to_try = [
    "AdnosNghia2004@",
    "postgres",
    "admin",
    "123456",
    ""
]

print("🔍 Testing PostgreSQL connection...")
print(f"Host: localhost")
print(f"Port: 5432")
print(f"Database: lawvn")
print(f"User: postgres")
print()

for password in passwords_to_try:
    try:
        print(f"Trying password: '{password}'... ", end="")
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="lawvn",
            user="postgres",
            password=password
        )
        print("✅ SUCCESS!")
        print(f"\n✅ Correct password: {password}")
        print(f"\nUpdate your .env file:")
        print(f"DATABASE_URL=postgresql://postgres:{password.replace('@', '%40')}@localhost:5432/lawvn")
        conn.close()
        break
    except psycopg2.OperationalError as e:
        if "password authentication failed" in str(e):
            print("❌ Wrong password")
        elif "does not exist" in str(e):
            print("❌ Database 'lawvn' not found")
        else:
            print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
else:
    print("\n❌ None of the common passwords worked.")
    print("\nPlease enter your PostgreSQL password manually:")
    manual_password = input("Password: ")
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="lawvn",
            user="postgres",
            password=manual_password
        )
        print("✅ SUCCESS!")
        print(f"\nUpdate your .env file:")
        print(f"DATABASE_URL=postgresql://postgres:{manual_password.replace('@', '%40')}@localhost:5432/lawvn")
        conn.close()
    except Exception as e:
        print(f"❌ Still failed: {e}")
