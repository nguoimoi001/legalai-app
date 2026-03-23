"""
Parallel Processing Wrapper for LegalAI Service
Xử lý nhiều điều khoản đồng thời để tăng tốc độ
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Optional
from ai_service_v2 import get_ai_service

class ParallelLegalAIService:
    """Wrapper xử lý song song nhiều điều khoản"""
    
    def __init__(self, max_workers: int = 3):
        """
        Args:
            max_workers: Số lượng điều khoản xử lý đồng thời (khuyến nghị 2-3)
        """
        self.service = get_ai_service()
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    def analyze_clause_sync(self, clause_text: str, clause_number: int) -> Dict:
        """Wrapper đồng bộ cho analyze_clause"""
        return self.service.analyze_clause(clause_text, clause_number)
    
    async def analyze_clause_async(self, clause_text: str, clause_number: int) -> Dict:
        """Phân tích 1 điều khoản bất đồng bộ"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.analyze_clause_sync,
            clause_text,
            clause_number
        )
    
    async def analyze_contract_parallel(self, clauses: List[Dict], context: Optional[Dict] = None) -> Dict:
        """
        Phân tích toàn bộ hợp đồng với xử lý song song
        
        Args:
            clauses: List[{"number": int, "title": str, "text": str}]
            context: Optional context (region, industry) - not used in v2 parallel
        
        Returns:
            Dict với cấu trúc giống ai_service_v2.analyze_contract()
        """
        # Note: context parameter is accepted for compatibility but not used in v2
        # V3 will use context for Rule Engine
        
        print(f"\n{'='*60}")
        print(f"[Parallel] Analyzing {len(clauses)} clauses with {self.max_workers} workers")
        if context:
            print(f"[Parallel] Context: {context} (not used in v2)")
        print(f"{'='*60}")
        
        # Tạo tasks cho tất cả điều khoản
        tasks = [
            self.analyze_clause_async(
                clause.get("text", ""),
                clause.get("number", i)
            )
            for i, clause in enumerate(clauses)
        ]
        
        # Chạy song song và đợi kết quả
        results = await asyncio.gather(*tasks)
        
        # Thêm title vào kết quả
        for result, clause in zip(results, clauses):
            result["clause_title"] = clause.get("title", "")
        
        # Tính toán thống kê
        counts = {"low": 0, "medium": 0, "high": 0}
        for r in results:
            counts[r["risk_level"]] += 1
        
        total = len(clauses)
        avg_risk = sum(r["risk_score"] for r in results) / total if total else 0
        avg_conf = sum(r.get("confidence", 0) for r in results) / total if total else 0
        
        return {
            "total_clauses": total,
            "risk_high_count": counts["high"],
            "risk_medium_count": counts["medium"],
            "risk_low_count": counts["low"],
            "overall_risk_score": avg_risk,
            "average_confidence": avg_conf,
            "clause_analyses": results,
            "pipeline_info": {
                "pipeline": "8-Stage Advanced RAG (Parallel)",
                "parallel_workers": self.max_workers,
                "mode": self.service.check_health()["mode"],
            },
        }
    
    def analyze_contract(self, clauses: List[Dict], context: Optional[Dict] = None) -> Dict:
        """Synchronous wrapper cho analyze_contract_parallel
        
        Args:
            clauses: List of clause dicts
            context: Optional context (region, industry) - passed to async method
        """
        return asyncio.run(self.analyze_contract_parallel(clauses, context))
    
    def __del__(self):
        """Cleanup executor khi object bị destroy"""
        self.executor.shutdown(wait=False)


# Singleton instance
_parallel_service = None

def get_parallel_service(max_workers: int = 3) -> ParallelLegalAIService:
    """Get singleton parallel service"""
    global _parallel_service
    if _parallel_service is None:
        _parallel_service = ParallelLegalAIService(max_workers=max_workers)
    return _parallel_service
