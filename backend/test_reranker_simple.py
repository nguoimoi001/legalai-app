"""
Simple test to verify reranker is working correctly.

Usage:
    python test_reranker_simple.py
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_service_v2 import Config, DocumentReranker


def test_reranker():
    """Simple test to verify reranker loads and works."""
    print("\n" + "="*60)
    print("🧪 SIMPLE RERANKER TEST")
    print("="*60)
    
    # Show config
    print(f"\nConfiguration:")
    print(f"  Reranker Type: {Config.RERANKER_TYPE}")
    print(f"  Model Name: {Config.RERANKER_MODEL}")
    
    # Initialize reranker
    print(f"\nInitializing reranker...")
    reranker = DocumentReranker()
    
    # Test data
    query = "Thời gian thử việc và mức lương thử việc"
    documents = [
        {
            "content": "Điều 25. Thời gian thử việc. Thời gian thử việc được thỏa thuận giữa hai bên nhưng không quá 60 ngày đối với trình độ đại học trở lên.",
            "metadata": {"source": "Bộ luật Lao động 2019", "dieu": "25"},
            "rrf_score": 0.15
        },
        {
            "content": "Điều 26. Tiền lương thử việc. Tiền lương thử việc do hai bên thỏa thuận nhưng ít nhất phải bằng 85% mức lương của công việc đó.",
            "metadata": {"source": "Bộ luật Lao động 2019", "dieu": "26"},
            "rrf_score": 0.18
        },
        {
            "content": "Điều 90. Tiền lương. Tiền lương là số tiền mà người sử dụng lao động trả cho người lao động theo thỏa thuận.",
            "metadata": {"source": "Bộ luật Lao động 2019", "dieu": "90"},
            "rrf_score": 0.08
        },
    ]
    
    print(f"\nTest query: {query}")
    print(f"Documents: {len(documents)}")
    
    # Rerank
    print(f"\nReranking...")
    try:
        reranked = reranker.rerank(query, documents, top_k=3)
        
        print(f"\n✅ Reranking successful!")
        print(f"\nResults (sorted by rerank_score):")
        print("─" * 60)
        
        for i, doc in enumerate(reranked, 1):
            score = doc.get("rerank_score", doc.get("rrf_score", 0))
            source = doc.get("metadata", {}).get("source", "?")
            dieu = doc.get("metadata", {}).get("dieu", "?")
            content_preview = doc["content"][:80] + "..."
            
            print(f"\n[{i}] Score: {score:.4f}")
            print(f"    Source: {source} - Điều {dieu}")
            print(f"    Content: {content_preview}")
        
        print("\n" + "─" * 60)
        print("✅ TEST PASSED")
        print("="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Reranking failed: {e}")
        import traceback
        traceback.print_exc()
        print("\n" + "="*60 + "\n")
        return False


if __name__ == "__main__":
    success = test_reranker()
    sys.exit(0 if success else 1)
