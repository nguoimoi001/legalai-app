#!/usr/bin/env python3
"""Quick test to check VectorStore status"""

import os
import sys
from pathlib import Path

# Check if vectorstore exists
VECTOR_STORE_PATH = Path("../Data/luat_vectorstore")

print("\n" + "="*60)
print("🔍 KIỂM TRA VECTORSTORE STATUS")
print("="*60)

print(f"\n📁 Path: {VECTOR_STORE_PATH.resolve()}")
print(f"   Exists: {VECTOR_STORE_PATH.exists()}")

if VECTOR_STORE_PATH.exists():
    files = list(VECTOR_STORE_PATH.glob("*"))
    print(f"\n📂 Files in vectorstore ({len(files)}):")
    for f in files:
        size_kb = f.stat().st_size / 1024
        print(f"   ✅ {f.name} ({size_kb:.1f} KB)")
    
    # Check metadata
    meta_file = VECTOR_STORE_PATH / "metadata.json"
    if meta_file.exists():
        import json
        with open(meta_file, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        print(f"\n📊 Metadata:")
        print(f"   Total chunks: {meta.get('total_chunks', 0)}")
        print(f"   Created: {meta.get('created_at', 'unknown')}")
        print(f"   Sources: {len(meta.get('sources', []))}")
        for src in meta.get('sources', []):
            print(f"      • {src['file']}: {src['chunks']} chunks")
        if meta.get('skipped_files'):
            print(f"   ⚠️  Skipped: {', '.join(meta['skipped_files'])}")
    
    # Try loading FAISS
    print(f"\n🧪 Testing FAISS load...")
    try:
        from langchain_community.vectorstores import FAISS
        from langchain_community.embeddings import HuggingFaceEmbeddings
        
        embeddings = HuggingFaceEmbeddings(
            model_name="intfloat/multilingual-e5-small",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        vectorstore = FAISS.load_local(
            str(VECTOR_STORE_PATH), 
            embeddings,
            allow_dangerous_deserialization=True
        )
        print(f"   ✅ FAISS loaded successfully!")
        
        # Try a simple search
        results = vectorstore.similarity_search("thử việc", k=2)
        print(f"   ✅ Search test: found {len(results)} results")
        if results:
            print(f"      Preview: {results[0].page_content[:100]}...")
        
    except Exception as e:
        print(f"   ❌ FAISS load failed: {e}")
    
    # Try loading BM25
    print(f"\n🧪 Testing BM25 load...")
    try:
        import pickle
        bm25_file = VECTOR_STORE_PATH / "bm25_data.pkl"
        with open(bm25_file, 'rb') as f:
            bm25_data = pickle.load(f)
        print(f"   ✅ BM25 loaded successfully!")
        print(f"   Chunks: {len(bm25_data['chunks'])}")
    except Exception as e:
        print(f"   ❌ BM25 load failed: {e}")

else:
    print("\n❌ VectorStore NOT FOUND!")
    print("\n💡 Cần chạy: python create_vectorstore.py")

print("\n" + "="*60 + "\n")
