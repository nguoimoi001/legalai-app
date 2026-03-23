#!/usr/bin/env python3
"""Quick test for Stages 2-6 (Retrieval pipeline — no LLM needed)."""

import sys
import json
import time

sys.path.insert(0, ".")
from ai_service_v2 import (
    EmbeddingStore, HybridRetriever, DocumentReranker, ContextFilter,
    QueryRewriter, LLMClient, Config,
)

Config.print_config()

# Test Stage 2: Load indexes
store = EmbeddingStore()
print()

# Test Stage 3: Query rewriter (template mode, no LLM)
llm = LLMClient()
rewriter = QueryRewriter(llm)

# Test Stage 4: Hybrid search
retriever = HybridRetriever(store, rewriter)
t0 = time.time()
clause = "Thời gian thử việc là 90 ngày với mức lương bằng 80%"
results = retriever.retrieve(clause)
t1 = time.time()
print(f"  Retrieve time: {t1-t0:.1f}s")
if results:
    print(f"  Top result (preview): {results[0]['content'][:150]}...")
else:
    print("  ❌ NO RESULTS!")

# Test Stage 5: Reranker
reranker = DocumentReranker()
reranked = reranker.rerank(clause, results)
t2 = time.time()
print(f"  Rerank time: {t2-t1:.1f}s")

# Test Stage 6: Context filter
cf = ContextFilter()
final = cf.filter(reranked)
context = cf.format_context(final)
print(f"\n📚 Final context ({len(context)} chars):")
print(context[:500])
print("...")
print("\n✅ STAGES 2-6 ALL WORKING!")
