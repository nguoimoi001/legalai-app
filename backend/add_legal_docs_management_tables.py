#!/usr/bin/env python3
"""
Migration: Add tables for Legal Documents Management feature
- Add reindex_tasks table
- Add audit_logs table  
- Add new columns to legal_documents table
"""

from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/legalai_db")

def main():
    print("\n" + "="*60)
    print("🔧 MIGRATION: Add Legal Documents Management Tables")
    print("="*60)
    
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        print("\n1️⃣ Creating reindex_tasks table...")
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS reindex_tasks (
                    id VARCHAR(50) PRIMARY KEY,
                    task_id VARCHAR(100) UNIQUE NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    progress INTEGER DEFAULT 0,
                    total_documents INTEGER,
                    processed_documents INTEGER DEFAULT 0,
                    current_document VARCHAR(500),
                    total_chunks INTEGER,
                    index_size_mb FLOAT,
                    error_message TEXT,
                    started_at TIMESTAMP,
                    completed_at TIMESTAMP,
                    duration_seconds INTEGER,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """))
            conn.commit()
            print("   ✅ reindex_tasks table created")
        except Exception as e:
            print(f"   ⚠️  Table might already exist: {e}")
        
        print("\n2️⃣ Creating indexes for reindex_tasks...")
        try:
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_reindex_task_id 
                ON reindex_tasks(task_id);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_reindex_status 
                ON reindex_tasks(status);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_reindex_started 
                ON reindex_tasks(started_at DESC);
            """))
            conn.commit()
            print("   ✅ Indexes created")
        except Exception as e:
            print(f"   ⚠️  Indexes might already exist: {e}")
        
        print("\n3️⃣ Creating audit_logs table...")
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id VARCHAR(50) PRIMARY KEY,
                    user_id VARCHAR(50) NOT NULL,
                    user_email VARCHAR(255) NOT NULL,
                    action VARCHAR(100) NOT NULL,
                    resource_type VARCHAR(50),
                    resource_id VARCHAR(100),
                    details JSONB,
                    ip_address VARCHAR(45),
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """))
            conn.commit()
            print("   ✅ audit_logs table created")
        except Exception as e:
            print(f"   ⚠️  Table might already exist: {e}")
        
        print("\n4️⃣ Creating indexes for audit_logs...")
        try:
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_audit_user 
                ON audit_logs(user_id);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_audit_action 
                ON audit_logs(action);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_audit_created_at 
                ON audit_logs(created_at DESC);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_audit_resource 
                ON audit_logs(resource_type, resource_id);
            """))
            conn.commit()
            print("   ✅ Indexes created")
        except Exception as e:
            print(f"   ⚠️  Indexes might already exist: {e}")
        
        print("\n5️⃣ Adding new columns to legal_documents...")
        
        # Check and add file_path column
        result = conn.execute(text("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'legal_documents' AND column_name = 'file_path';
        """))
        if not result.fetchone():
            print("   Adding file_path column...")
            conn.execute(text("""
                ALTER TABLE legal_documents 
                ADD COLUMN file_path TEXT;
            """))
            conn.commit()
            print("   ✅ file_path column added")
        else:
            print("   ✅ file_path column already exists")
        
        # Check and add file_size column
        result = conn.execute(text("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'legal_documents' AND column_name = 'file_size';
        """))
        if not result.fetchone():
            print("   Adding file_size column...")
            conn.execute(text("""
                ALTER TABLE legal_documents 
                ADD COLUMN file_size INTEGER;
            """))
            conn.commit()
            print("   ✅ file_size column added")
        else:
            print("   ✅ file_size column already exists")
        
        # Check and add text_length column
        result = conn.execute(text("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'legal_documents' AND column_name = 'text_length';
        """))
        if not result.fetchone():
            print("   Adding text_length column...")
            conn.execute(text("""
                ALTER TABLE legal_documents 
                ADD COLUMN text_length INTEGER;
            """))
            conn.commit()
            print("   ✅ text_length column added")
        else:
            print("   ✅ text_length column already exists")
        
        # Check and add updated_at column
        result = conn.execute(text("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'legal_documents' AND column_name = 'updated_at';
        """))
        if not result.fetchone():
            print("   Adding updated_at column...")
            conn.execute(text("""
                ALTER TABLE legal_documents 
                ADD COLUMN updated_at TIMESTAMP DEFAULT NOW();
            """))
            conn.commit()
            print("   ✅ updated_at column added")
        else:
            print("   ✅ updated_at column already exists")
        
        print("\n6️⃣ Verifying migration...")
        
        # Verify reindex_tasks table
        result = conn.execute(text("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_name = 'reindex_tasks';
        """))
        if result.scalar() > 0:
            print("   ✅ reindex_tasks table exists")
        
        # Verify audit_logs table
        result = conn.execute(text("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_name = 'audit_logs';
        """))
        if result.scalar() > 0:
            print("   ✅ audit_logs table exists")
        
        # Verify legal_documents columns
        result = conn.execute(text("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'legal_documents' 
            AND column_name IN ('file_path', 'file_size', 'text_length', 'updated_at');
        """))
        columns = [row[0] for row in result]
        print(f"   ✅ legal_documents has {len(columns)}/4 new columns: {', '.join(columns)}")
        
        print("\n" + "="*60)
        print("✅ Migration completed successfully!")
        print("="*60 + "\n")

def rollback():
    """Rollback migration - removes tables and columns"""
    print("\n" + "="*60)
    print("🔄 ROLLBACK: Remove Legal Documents Management Tables")
    print("="*60)
    
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        print("\n1️⃣ Dropping reindex_tasks table...")
        conn.execute(text("DROP TABLE IF EXISTS reindex_tasks CASCADE;"))
        conn.commit()
        print("   ✅ reindex_tasks table dropped")
        
        print("\n2️⃣ Dropping audit_logs table...")
        conn.execute(text("DROP TABLE IF EXISTS audit_logs CASCADE;"))
        conn.commit()
        print("   ✅ audit_logs table dropped")
        
        print("\n3️⃣ Removing columns from legal_documents...")
        try:
            conn.execute(text("""
                ALTER TABLE legal_documents 
                DROP COLUMN IF EXISTS file_path,
                DROP COLUMN IF EXISTS file_size,
                DROP COLUMN IF EXISTS text_length,
                DROP COLUMN IF EXISTS updated_at;
            """))
            conn.commit()
            print("   ✅ Columns removed")
        except Exception as e:
            print(f"   ⚠️  Error removing columns: {e}")
        
        print("\n" + "="*60)
        print("✅ Rollback completed!")
        print("="*60 + "\n")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "rollback":
        rollback()
    else:
        main()

