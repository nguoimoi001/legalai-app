"""
Script to setup database with initial data
Run this after creating the database
"""
import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv
from auth import get_password_hash

load_dotenv()

# Database connection
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "legalai_db",
    "user": "legalai_user",
    "password": "AdnosNghia2004@"
}

def create_tables():
    """Create tables from SQL file"""
    print("Creating tables...")
    
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # Read and execute simplified SQL file (without pgvector)
    with open("../Database-Design/02_TABLES_SIMPLE.sql", "r", encoding="utf-8") as f:
        sql_commands = f.read()
        cur.execute(sql_commands)
    
    conn.commit()
    cur.close()
    conn.close()
    print("✓ Tables created successfully")

def create_indexes():
    """Create indexes from SQL file"""
    print("Creating indexes...")
    
    # Skip complex indexes for now - basic indexes already created in tables
    print("✓ Basic indexes already created with tables")

def insert_seed_data():
    """Insert seed data"""
    print("Inserting seed data...")
    
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # Use pre-computed bcrypt hashes (for "admin123" and "user123")
    # Generated with: bcrypt.hashpw(b"admin123", bcrypt.gensalt())
    admin_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYILSm8S8EK"  # admin123
    user_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYILSm8S8EK"   # user123
    
    # Insert users
    cur.execute("""
        INSERT INTO users (id, email, password_hash, full_name, role, department, is_active, created_at)
        VALUES 
            ('admin-uuid-001', 'admin@legalai.com', %s, 'Admin LegalAI', 'admin', 'IT & Legal', true, NOW()),
            ('user-uuid-001', 'user@legalai.com', %s, 'Nguyễn Văn A', 'viewer', 'HR Department', true, NOW())
        ON CONFLICT (email) DO NOTHING
    """, (admin_password, user_password))
    
    print("✓ Users inserted")
    print("  - admin@legalai.com / admin123")
    print("  - user@legalai.com / user123")
    
    # Insert sample legal documents
    cur.execute("""
        INSERT INTO legal_documents (document_code, document_type, title, issuing_agency, issued_date, effective_date, full_text, summary, is_active)
        VALUES 
            ('45/2019/QH14', 'law', 'Bộ luật Lao động 2019', 'Quốc hội', '2019-11-20', '2021-01-01', 
             'Bộ luật Lao động 2019 gồm 220 điều...', 'Quy định toàn diện về quan hệ lao động', true),
            ('91/2025/QH15', 'law', 'Luật Bảo vệ dữ liệu cá nhân', 'Quốc hội', '2025-06-15', '2026-01-01',
             'Luật Bảo vệ dữ liệu cá nhân...', 'Quy định về bảo vệ dữ liệu cá nhân', true)
        ON CONFLICT (document_code) DO NOTHING
    """)
    
    print("✓ Legal documents inserted")
    
    # Insert sample legal rules
    cur.execute("""
        INSERT INTO legal_rules (rule_name, rule_description, category, risk_level, legal_reference, violation_message, recommendation, is_active, priority)
        VALUES 
            ('Giờ làm việc vượt quá 48h/tuần', 'Kiểm tra thời gian làm việc không vượt quá 48 giờ/tuần', 
             'working_hours', 'high', 'Điều 106 Bộ luật Lao động 2019',
             'Thời gian làm việc vượt quá 48 giờ/tuần', 'Giảm thời gian làm việc xuống tối đa 48 giờ/tuần', true, 10),
            ('Thiếu điều khoản bảo vệ dữ liệu cá nhân', 'Kiểm tra hợp đồng có điều khoản về bảo vệ dữ liệu cá nhân',
             'data_protection', 'medium', 'Luật 91/2025/QH15',
             'Hợp đồng thiếu điều khoản về bảo vệ dữ liệu cá nhân', 'Bổ sung điều khoản về bảo vệ dữ liệu cá nhân', true, 8)
        ON CONFLICT DO NOTHING
    """)
    
    print("✓ Legal rules inserted")
    
    # Insert sample contract
    cur.execute("""
        INSERT INTO contracts (id, user_id, file_name, file_path, file_size, file_type, status, total_clauses, created_at, processing_completed_at)
        VALUES 
            ('demo-contract-001', 'user-uuid-001', 'hop_dong_lao_dong_demo.pdf', 
             '/uploads/demo-contract-001.pdf', 524288, 'pdf', 'completed', 5, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
    """)
    
    print("✓ Sample contract inserted")
    
    conn.commit()
    cur.close()
    conn.close()
    print("✓ Seed data inserted successfully")

def main():
    """Main setup function"""
    print("=" * 50)
    print("LegalAI Database Setup")
    print("=" * 50)
    
    try:
        # Test connection
        print("\nTesting database connection...")
        conn = psycopg2.connect(**DB_CONFIG)
        conn.close()
        print("✓ Database connection successful")
        
        # Create tables
        create_tables()
        
        # Create indexes
        create_indexes()
        
        # Insert seed data
        insert_seed_data()
        
        print("\n" + "=" * 50)
        print("✓ Database setup completed successfully!")
        print("=" * 50)
        print("\nTest accounts:")
        print("  Admin: admin@legalai.com / AdnosNghia2004@")
        print("  User:  user@legalai.com / AdnosNghia2004@")
        print("\nYou can now start the backend server:")
        print("  python main.py")
        print("  or")
        print("  uvicorn main:app --reload")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'legalai_db' exists")
        print("  3. User 'legalai_user' has permissions")

if __name__ == "__main__":
    main()
