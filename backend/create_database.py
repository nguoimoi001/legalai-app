"""
Simple script to create database and user
Run this first before setup_database.py
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

print("=" * 60)
print("LegalAI - Create Database Script")
print("=" * 60)

# Get PostgreSQL password
print("\nNhập password của PostgreSQL user 'postgres':")
postgres_password = input("Password: ").strip()

if not postgres_password:
    print("❌ Password không được để trống!")
    exit(1)

try:
    # Connect to PostgreSQL server
    print("\n🔄 Đang kết nối PostgreSQL server...")
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="postgres",
        user="postgres",
        password=postgres_password
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    print("✅ Kết nối thành công!")
    
    # Check if database exists
    print("\n🔄 Kiểm tra database legalai_db...")
    cur.execute("SELECT 1 FROM pg_database WHERE datname='legalai_db'")
    exists = cur.fetchone()
    
    if exists:
        print("⚠️  Database legalai_db đã tồn tại")
        print("Bạn có muốn xóa và tạo lại? (y/n): ", end="")
        choice = input().strip().lower()
        if choice == 'y':
            print("🔄 Đang xóa database cũ...")
            cur.execute("DROP DATABASE legalai_db")
            print("✅ Đã xóa database cũ")
        else:
            print("ℹ️  Giữ nguyên database hiện tại")
            conn.close()
            exit(0)
    
    # Create database
    print("\n🔄 Đang tạo database legalai_db...")
    cur.execute("CREATE DATABASE legalai_db OWNER postgres ENCODING 'UTF8'")
    print("✅ Database legalai_db đã được tạo!")
    
    # Check if user exists
    print("\n🔄 Kiểm tra user legalai_user...")
    cur.execute("SELECT 1 FROM pg_roles WHERE rolname='legalai_user'")
    user_exists = cur.fetchone()
    
    if not user_exists:
        print("🔄 Đang tạo user legalai_user...")
        cur.execute("CREATE USER legalai_user WITH PASSWORD 'AdnosNghia2004@'")
        print("✅ User legalai_user đã được tạo!")
    else:
        print("ℹ️  User legalai_user đã tồn tại")
    
    # Grant privileges
    print("\n🔄 Đang cấp quyền...")
    cur.execute("GRANT ALL PRIVILEGES ON DATABASE legalai_db TO legalai_user")
    cur.execute("ALTER DATABASE legalai_db OWNER TO legalai_user")
    print("✅ Đã cấp quyền cho legalai_user")
    
    cur.close()
    conn.close()
    
    # Connect to new database to grant schema privileges
    print("\n🔄 Đang cấu hình schema...")
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="legalai_db",
        user="postgres",
        password=postgres_password
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    
    # Enable extensions
    print("🔄 Đang enable extensions...")
    cur.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    cur.execute('CREATE EXTENSION IF NOT EXISTS "pg_trgm"')
    print("✅ Extensions đã được enable")
    
    # Grant schema privileges
    cur.execute("GRANT ALL ON SCHEMA public TO legalai_user")
    cur.execute("GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO legalai_user")
    cur.execute("GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO legalai_user")
    cur.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO legalai_user")
    cur.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO legalai_user")
    print("✅ Schema privileges đã được cấp")
    
    cur.close()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ HOÀN THÀNH!")
    print("=" * 60)
    print("\nDatabase đã sẵn sàng:")
    print("  📦 Database: legalai_db")
    print("  👤 User: legalai_user")
    print("  🔑 Password: AdnosNghia2004@")
    print("  🌐 Host: localhost")
    print("  🔌 Port: 5432")
    print("\nBước tiếp theo:")
    print("  python setup_database.py")
    
except psycopg2.Error as e:
    print(f"\n❌ Lỗi PostgreSQL: {e}")
    print("\nKiểm tra:")
    print("  1. PostgreSQL đang chạy")
    print("  2. Password đúng")
    print("  3. Port 5432 không bị chặn")
except Exception as e:
    print(f"\n❌ Lỗi: {e}")
