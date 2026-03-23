"""
Migration script to create dynamic rules tables
Run this to set up the database for dynamic rule management
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv()

def run_migration():
    """Run the dynamic rules migration"""
    
    # Database connection
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "lawvn"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "1")  # Default password from .env
    )
    
    try:
        cursor = conn.cursor()
        
        print("🚀 Starting Dynamic Rules Migration...")
        print("=" * 60)
        
        # Read SQL file
        sql_file = os.path.join(
            os.path.dirname(__file__),
            "..",
            "Database-Design",
            "10_DYNAMIC_RULES_TABLES.sql"
        )
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql = f.read()
        
        # Execute migration
        cursor.execute(sql)
        conn.commit()
        
        # Verify tables created
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('rules', 'rule_parameters', 'rule_audit_logs')
            ORDER BY table_name
        """)
        
        tables = cursor.fetchall()
        
        print("\n✅ Migration completed successfully!")
        print(f"📊 Created {len(tables)} tables:")
        for table in tables:
            print(f"   - {table[0]}")
        
        # Count rules and parameters
        cursor.execute("SELECT COUNT(*) FROM rules")
        rule_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM rule_parameters")
        param_count = cursor.fetchone()[0]
        
        print(f"\n📝 Migrated {rule_count} rules")
        print(f"⚙️  Created {param_count} parameters")
        
        print("\n" + "=" * 60)
        print("✨ Dynamic Rule Management System is ready!")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Migration failed: {e}")
        raise
    
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    run_migration()
