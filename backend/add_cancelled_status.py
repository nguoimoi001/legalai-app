#!/usr/bin/env python3
"""
Migration: Add 'cancelled' status to ContractStatus enum
"""

from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/lawvn")

def main():
    print("\n" + "="*60)
    print("🔧 MIGRATION: Add 'cancelled' to ContractStatus enum")
    print("="*60)
    
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Check if 'cancelled' already exists
        result = conn.execute(text("""
            SELECT EXISTS (
                SELECT 1 FROM pg_enum 
                WHERE enumlabel = 'cancelled' 
                AND enumtypid = (
                    SELECT oid FROM pg_type WHERE typname = 'contractstatus'
                )
            );
        """))
        exists = result.scalar()
        
        if exists:
            print("✅ 'cancelled' status already exists")
            return
        
        # Add 'cancelled' to enum
        print("Adding 'cancelled' to ContractStatus enum...")
        conn.execute(text("""
            ALTER TYPE contractstatus ADD VALUE 'cancelled';
        """))
        conn.commit()
        
        print("✅ Migration complete!")
        print("\nNew ContractStatus values:")
        result = conn.execute(text("""
            SELECT enumlabel FROM pg_enum 
            WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'contractstatus')
            ORDER BY enumsortorder;
        """))
        for row in result:
            print(f"  - {row[0]}")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
