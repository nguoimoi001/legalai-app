"""
Test script to compare different reranker models:
- MS MARCO MiniLM (default)
- ViRanker (Vietnamese-specialized)
- Qwen3-Reranker-0.6B (SOTA 2026)

Usage:
    python test_reranker_comparison.py
"""

import os
import sys
import time
import json
from typing import List, Dict

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_service_v2 import (
    Config, EmbeddingStore, QueryRewriter, HybridRetriever,
    DocumentReranker, LLMClient
)


# Test clauses (Vietnamese labor law scenarios)
TEST_CLAUSES = [
    {
        "text": "Thời gian thử việc là 90 ngày với mức lương bằng 80% lương chính thức.",
        "expected_risk": "high",
        "reason": "Lương thử việc < 85% (vi phạm Điều 25 BLLĐ)"
    },
    {
        "text": "Người lao động được nghỉ phép năm 12 ngày/năm, nghỉ lễ theo quy định.",
        "expected_risk": "low",
        "reason": "Đúng quy định (Điều 113 BLLĐ)"
    },
    {
        "text": "Công ty có quyền thu thập và sử dụng dữ liệu cá nhân của nhân viên cho mục đích nội bộ.",
        "expected_risk": "high",
        "reason": "Thiếu đồng ý rõ ràng (vi phạm PDPD)"
    },
    {
        "text": "Thời giờ làm việc là 8 giờ/ngày, 48 giờ/tuần. Làm thêm giờ được trả 150% lương.",
        "expected_risk": "low",
        "reason": "Đúng quy định (Điều 105, 107 BLLĐ)"
    },
    {
        "text": "Nhân viên cam kết làm việc tối thiểu 5 năm, nếu nghỉ sớm phải bồi thường 100 triệu đồng.",
        "expected_risk": "high",
        "reason": "Điều khoản ràng buộc quá mức, không hợp lý"
    },
]


def test_reranker(reranker_type: str) -> Dict:
    """Test a specific reranker model."""
    print(f"\n{'='*70}")
    print(f"🧪 TESTING RERANKER: {reranker_type.upper()}")
    print(f"{'='*70}")
    
    # Override config
    original_type = Config.RERANKER_TYPE
    Config.RERANKER_TYPE = reranker_type
    Config.RERANKER_MODEL = Config._RERANKER_MODELS.get(
        reranker_type, 
        Config._RERANKER_MODELS["ms-marco"]
    )
    
    try:
        # Initialize components
        print(f"[Init] Loading components...")
        start_init = time.time()
        
        store = EmbeddingStore()
        llm_client = LLMClient()
        rewriter = QueryRewriter(llm_client)
        retriever = HybridRetriever(store, rewriter)
        reranker = DocumentReranker()
        
        init_time = time.time() - start_init
        print(f"[Init] ✅ Components loaded in {init_time:.2f}s")
        
        # Test each clause
        results = []
        total_retrieval_time = 0
        total_rerank_time = 0
        
        for i, test_case in enumerate(TEST_CLAUSES, 1):
            print(f"\n[Test {i}/{len(TEST_CLAUSES)}] {test_case['text'][:60]}...")
            
            # Stage 4: Hybrid Retrieval
            t0 = time.time()
            retrieved = retriever.retrieve(test_case["text"])
            retrieval_time = time.time() - t0
            total_retrieval_time += retrieval_time
            
            # Stage 5: Reranking
            t0 = time.time()
            reranked = reranker.rerank(test_case["text"], retrieved)
            rerank_time = time.time() - t0
            total_rerank_time += rerank_time
            
            # Analyze results
            top_doc = reranked[0] if reranked else None
            result = {
                "clause": test_case["text"][:80],
                "expected_risk": test_case["expected_risk"],
                "retrieved_count": len(retrieved),
                "reranked_count": len(reranked),
                "top_score": top_doc["rerank_score"] if top_doc else 0,
                "top_source": top_doc.get("metadata", {}).get("source", "?") if top_doc else "none",
                "retrieval_time_ms": int(retrieval_time * 1000),
                "rerank_time_ms": int(rerank_time * 1000),
            }
            results.append(result)
            
            print(f"  Retrieved: {len(retrieved)} → Reranked: {len(reranked)}")
            if top_doc:
                print(f"  Top score: {top_doc['rerank_score']:.4f}")
                print(f"  Source: {result['top_source']}")
            print(f"  Time: retrieval={retrieval_time*1000:.0f}ms, rerank={rerank_time*1000:.0f}ms")
        
        # Summary
        avg_retrieval = total_retrieval_time / len(TEST_CLAUSES)
        avg_rerank = total_rerank_time / len(TEST_CLAUSES)
        avg_total = avg_retrieval + avg_rerank
        
        summary = {
            "reranker_type": reranker_type,
            "model_name": Config.RERANKER_MODEL,
            "init_time_s": round(init_time, 2),
            "avg_retrieval_ms": int(avg_retrieval * 1000),
            "avg_rerank_ms": int(avg_rerank * 1000),
            "avg_total_ms": int(avg_total * 1000),
            "total_tests": len(TEST_CLAUSES),
            "results": results,
        }
        
        print(f"\n{'─'*70}")
        print(f"📊 SUMMARY - {reranker_type.upper()}")
        print(f"{'─'*70}")
        print(f"  Model: {Config.RERANKER_MODEL}")
        print(f"  Init time: {init_time:.2f}s")
        print(f"  Avg retrieval: {avg_retrieval*1000:.0f}ms")
        print(f"  Avg rerank: {avg_rerank*1000:.0f}ms")
        print(f"  Avg total: {avg_total*1000:.0f}ms")
        print(f"  Tests: {len(TEST_CLAUSES)}")
        
        return summary
        
    except Exception as e:
        print(f"\n❌ ERROR testing {reranker_type}: {e}")
        import traceback
        traceback.print_exc()
        return {
            "reranker_type": reranker_type,
            "error": str(e),
        }
    finally:
        # Restore original config
        Config.RERANKER_TYPE = original_type


def compare_rerankers():
    """Compare all reranker models."""
    print("\n" + "="*70)
    print("🔬 RERANKER COMPARISON TEST")
    print("="*70)
    print(f"Testing {len(TEST_CLAUSES)} Vietnamese labor law clauses")
    print(f"Models: MS MARCO, ViRanker, Qwen3-0.6B")
    print("="*70)
    
    # Test all models
    models = ["ms-marco", "viranker", "qwen3-0.6b"]
    all_results = []
    
    for model in models:
        result = test_reranker(model)
        all_results.append(result)
        time.sleep(2)  # Cool down between tests
    
    # Final comparison
    print("\n" + "="*70)
    print("📊 FINAL COMPARISON")
    print("="*70)
    
    comparison_table = []
    for r in all_results:
        if "error" not in r:
            comparison_table.append({
                "Model": r["reranker_type"],
                "Init (s)": r["init_time_s"],
                "Retrieval (ms)": r["avg_retrieval_ms"],
                "Rerank (ms)": r["avg_rerank_ms"],
                "Total (ms)": r["avg_total_ms"],
            })
    
    # Print table
    if comparison_table:
        print(f"\n{'Model':<15} {'Init (s)':<10} {'Retrieval':<12} {'Rerank':<10} {'Total':<10}")
        print("─" * 70)
        for row in comparison_table:
            print(f"{row['Model']:<15} {row['Init (s)']:<10} "
                  f"{row['Retrieval']:<12} {row['Rerank']:<10} {row['Total']:<10}")
    
    # Save results
    output_file = "reranker_comparison_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Results saved to: {output_file}")
    
    # Recommendations
    print("\n" + "="*70)
    print("💡 RECOMMENDATIONS")
    print("="*70)
    print("1. MS MARCO MiniLM:")
    print("   - Pros: Fast, lightweight (120MB), general-purpose")
    print("   - Cons: Not optimized for Vietnamese")
    print("   - Use case: Quick testing, resource-constrained environments")
    print()
    print("2. ViRanker:")
    print("   - Pros: Vietnamese-specialized, high accuracy for Vietnamese text")
    print("   - Cons: Larger model (~2GB), slower init")
    print("   - Use case: Production Vietnamese RAG systems (RECOMMENDED)")
    print()
    print("3. Qwen3-Reranker-0.6B:")
    print("   - Pros: SOTA 2026, multilingual, good balance")
    print("   - Cons: Medium size (~600MB)")
    print("   - Use case: Multilingual systems, latest technology")
    print("="*70)


if __name__ == "__main__":
    compare_rerankers()
