"""
Script to run progress tracking migration
Adds processing_progress, current_clause_index, and processing_message columns
"""

import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

def run_migration():
    """Run the progress tracking migration"""
    
    # Database connection
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "legalai_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres")
    )
    
    cursor = conn.cursor()
    
    try:
        print("🔄 Running progress tracking migration...")
        
        # Add columns
        cursor.execute("""
            ALTER TABLE contracts 
            ADD COLUMN IF NOT EXISTS processing_progress INTEGER DEFAULT 0,
            ADD COLUMN IF NOT EXISTS current_clause_index INTEGER DEFAULT 0,
            ADD COLUMN IF NOT EXISTS processing_message VARCHAR(255);
        """)
        
        print("✅ Added progress tracking columns")
        
        # Add comments
        cursor.execute("""
            COMMENT ON COLUMN contracts.processing_progress IS 'Progress percentage (0-100) for contract analysis';
            COMMENT ON COLUMN contracts.current_clause_index IS 'Index of clause currently being processed';
            COMMENT ON COLUMN contracts.processing_message IS 'Current processing step message';
        """)
        
        print("✅ Added column comments")
        
        # Update existing processing contracts
        cursor.execute("""
            UPDATE contracts 
            SET processing_progress = 0,
                current_clause_index = 0,
                processing_message = 'Đang xử lý...'
            WHERE status = 'processing' 
              AND processing_progress IS NULL;
        """)
        
        processing_count = cursor.rowcount
        print(f"✅ Updated {processing_count} processing contracts")
        
        # Update completed contracts
        cursor.execute("""
            UPDATE contracts 
            SET processing_progress = 100,
                processing_message = 'Hoàn thành phân tích'
            WHERE status = 'completed' 
              AND processing_progress IS NULL;
        """)
        
        completed_count = cursor.rowcount
        print(f"✅ Updated {completed_count} completed contracts")
        
        # Update failed contracts
        cursor.execute("""
            UPDATE contracts 
            SET processing_progress = 0,
                processing_message = 'Phân tích thất bại'
            WHERE status = 'failed' 
              AND processing_progress IS NULL;
        """)
        
        failed_count = cursor.rowcount
        print(f"✅ Updated {failed_count} failed contracts")
        
        # Commit changes
        conn.commit()
        
        print("\n✅ Migration completed successfully!")
        print(f"   - Processing contracts: {processing_count}")
        print(f"   - Completed contracts: {completed_count}")
        print(f"   - Failed contracts: {failed_count}")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Migration failed: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    run_migration()
