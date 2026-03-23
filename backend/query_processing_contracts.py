#!/usr/bin/env python3
"""
Query contracts with processing status directly from DB
"""

from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/lawvn")

def main():
    print("\n" + "="*60)
    print("🔍 Query Processing Contracts")
    print("="*60)
    
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Query processing contracts
        result = conn.execute(text("""
            SELECT id, file_name, status, uploaded_at, processing_progress, error_message
            FROM contracts
            WHERE status = 'processing'
            ORDER BY uploaded_at DESC;
        """))
        
        rows = result.fetchall()
        
        if not rows:
            print("\n✅ Không có contract nào đang processing")
        else:
            print(f"\n⚠️  Tìm thấy {len(rows)} contracts đang processing:")
            for row in rows:
                print(f"\n  ID: {row[0]}")
                print(f"  File: {row[1]}")
                print(f"  Status: {row[2]}")
                print(f"  Uploaded: {row[3]}")
                print(f"  Progress: {row[4]}%")
                print(f"  Error: {row[5]}")
        
        # Also check recent contracts
        print("\n📋 10 contracts gần nhất:")
        result = conn.execute(text("""
            SELECT file_name, status, uploaded_at
            FROM contracts
            ORDER BY uploaded_at DESC
            LIMIT 10;
        """))
        
        for row in result:
            print(f"  - {row[0][:40]:40} | {row[1]:12} | {row[2]}")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
