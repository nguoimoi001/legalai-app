#!/usr/bin/env python3
"""
Fix: Mark all processing contracts as failed
(Contracts bị ngắt khi tắt web)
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
    print("🔧 FIX: Mark abandoned contracts as failed")
    print("="*60)
    
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Tìm tất cả contracts đang processing
        processing = session.query(Contract).filter(
            Contract.status == ContractStatus.processing
        ).all()
        
        if not processing:
            print("✅ Không có contract nào đang processing")
            return
        
        print(f"\n📋 Tìm thấy {len(processing)} contracts đang processing:")
        for contract in processing:
            print(f"  - {contract.file_name} (ID: {contract.id})")
            print(f"    Uploaded: {contract.uploaded_at}")
            print(f"    Progress: {contract.processing_progress}%")
        
        # Mark tất cả là failed
        count = 0
        for contract in processing:
            contract.status = ContractStatus.failed
            contract.error_message = "Phân tích bị ngắt do người dùng tắt trình duyệt"
            contract.processing_progress = 0
            count += 1
        
        session.commit()
        
        print(f"\n✅ Đã mark {count} contracts thành 'failed'")
        print("="*60 + "\n")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Error: {e}")
        print("="*60 + "\n")
    finally:
        session.close()

if __name__ == "__main__":
    main()
