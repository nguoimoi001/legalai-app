#!/usr/bin/env python3
"""
Check contract statuses in database
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os
from models import Contract, ContractStatus

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/lawvn")

def main():
    print("\n" + "="*60)
    print("📊 Contract Status Report")
    print("="*60)
    
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Count by status
        statuses = {
            'pending': ContractStatus.pending,
            'processing': ContractStatus.processing,
            'completed': ContractStatus.completed,
            'failed': ContractStatus.failed,
        }
        
        for name, status in statuses.items():
            count = session.query(Contract).filter(Contract.status == status).count()
            print(f"{name:12} : {count}")
        
        print(f"{'cancelled':12} : 0 (not used - mark as failed instead)")
        
        # Show recent contracts
        print("\n📋 Recent contracts (last 10):")
        recent = session.query(Contract).order_by(Contract.uploaded_at.desc()).limit(10).all()
        for contract in recent:
            print(f"  - {contract.file_name[:40]:40} | {contract.status.value:12} | {contract.uploaded_at}")
        
        print("="*60 + "\n")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Error: {e}")
        print("="*60 + "\n")
    finally:
        session.close()

if __name__ == "__main__":
    main()
