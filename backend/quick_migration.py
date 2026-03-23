"""Quick migration - Add progress columns"""
import psycopg2

conn = psycopg2.connect("postgresql://postgres:1@localhost:5432/lawvn")
cursor = conn.cursor()

try:
    cursor.execute("""
        ALTER TABLE contracts 
        ADD COLUMN IF NOT EXISTS processing_progress INTEGER DEFAULT 0,
        ADD COLUMN IF NOT EXISTS current_clause_index INTEGER DEFAULT 0,
        ADD COLUMN IF NOT EXISTS processing_message VARCHAR(255);
    """)
    conn.commit()
    print("✅ Migration completed!")
except Exception as e:
    print(f"❌ Error: {e}")
    conn.rollback()
finally:
    cursor.close()
    conn.close()
