"""
LegalAI Contract Analyzer - AI Service v3
HYBRID: Rule Engine + 8-Stage RAG Pipeline

NEW Architecture (Phase 2):
  ┌─── STAGE 0: Rule-Based Validation (NEW) ────────────────────┐
  │  - Check mandatory fields                                    │
  │  - Validate calculations (working hours, salary)             │
  │  - Detect legal violations                                   │
  │  - Categorize: LEGAL_VIOLATION vs MISSING_INFO              │
  └──────────────────────────────────────────────────────────────┘
                              ↓
  ┌─── STAGE 1-2: INDEX TIME (create_vectorstore.py) ───────────┐
  │  Stage 1: Data Processing                                    │
  │  Stage 2: Embedding + Build FAISS & BM25                     │
  └──────────────────────────────────────────────────────────────┘
                              ↓
  ┌─── STAGE 3-8: RAG Pipeline (ENHANCED) ──────────────────────┐
  │  Stage 3: Query Rewrite                                      │
  │  Stage 4: Hybrid Retrieval (FAISS + BM25 + RRF)             │
  │  Stage 5: Reranker (Cross-Encoder)                           │
  │  Stage 6: Context Filter                                     │
  │  Stage 7: LLM Generator (WITH RULE CONTEXT) ← ENHANCED       │
  │  Stage 8: Answer Verification (WITH RULE VALIDATION)         │
  └──────────────────────────────────────────────────────────────┘

Key Improvements:
- Rule Engine catches calculation errors (48h/week, minimum wage)
- Clear distinction: Legal Violation vs Missing Info
- LLM gets rule results as additional context
- Reduced hallucination through rule constraints
"""

# Import everything from v2
from ai_service_v2 import *

# Import Rule Engine
from rules import RuleEngine


class LegalAIServiceV3(LegalAIService):
    """
    Enhanced AI Service with Rule Engine integration
    Extends v2 with rule-based validation layer
    """
    
    def __init__(self):
        """Initialize with Rule Engine"""
        super().__init__()
        
        # NEW: Initialize Rule Engine
        self.rule_engine = RuleEngine()
        print("[Stage 0] Rule Engine initialized")
        print(f"           Loaded {len(self.rule_engine.rules)} rules")
    
    def analyze_clause(self, clause_text: str, clause_number: int = 0, context: Optional[Dict] = None) -> Dict:
        """
        Analyze one clause through HYBRID pipeline:
        Stage 0 (Rule Engine) → Stages 3-8 (RAG)
        
        Args:
            clause_text: Text of the clause
            clause_number: Clause number for tracking
            context: Additional context (region, industry, etc.)
        """
        t0 = time.time()
        print(f"\n{'─'*50}")
        print(f"[Pipeline] Clause #{clause_number}")
        
        # ═══════════════════════════════════════════════════════
        # STAGE 0: Rule-Based Validation (NEW)
        # ═══════════════════════════════════════════════════════
        print(f"[Stage 0] Running rule-based checks...")
        rule_results = self.rule_engine.check_clause(clause_text, context)
        
        # Filter out MISSING_INFO issues for individual clauses
        # (these should only be checked at full contract level)
        rule_results = [r for r in rule_results if r.category.value != 'missing_info']
        
        # Aggregate rule findings
        rule_summary = self._summarize_rule_results(rule_results)
        print(f"[Stage 0] ✓ Found {len(rule_results)} issues")
        print(f"           Critical: {rule_summary['critical_count']}, "
              f"High: {rule_summary['high_count']}, "
              f"Medium: {rule_summary['medium_count']}")
        
        # ═══════════════════════════════════════════════════════
        # STAGES 3-6: RAG Pipeline (UNCHANGED)
        # ═══════════════════════════════════════════════════════
        
        # Stage 4: Hybrid Retrieval (internally calls Stage 3: QueryRewrite)
        retrieved = self.hybrid_retriever.retrieve(clause_text)
        
        # Stage 5: Reranker
        reranked = self.reranker.rerank(clause_text, retrieved)
        
        # Stage 6: Context Filter
        filtered = self.context_filter.filter(reranked)
        context_str = ContextFilter.format_context(filtered)
        
        # ═══════════════════════════════════════════════════════
        # STAGE 7: LLM Generator (ENHANCED with rule context)
        # ═══════════════════════════════════════════════════════
        print(f"[Stage 7] Generating analysis with rule context...")
        analysis = self._generate_with_rules(
            clause_text=clause_text,
            legal_context=context_str,
            rule_results=rule_results,
            rule_summary=rule_summary
        )
        
        # ═══════════════════════════════════════════════════════
        # STAGE 8: Answer Verification (ENHANCED)
        # ═══════════════════════════════════════════════════════
        analysis = self.answer_verifier.verify(analysis, filtered)
        
        # Cross-check AI analysis with rule findings
        analysis = self._cross_validate_with_rules(analysis, rule_results)
        
        # ═══════════════════════════════════════════════════════
        # Enrich with metadata
        # ═══════════════════════════════════════════════════════
        elapsed = time.time() - t0
        analysis.update({
            "clause_number": clause_number,
            "clause_text": clause_text,
            "retrieved_docs_count": len(filtered),
            "pipeline_time_ms": int(elapsed * 1000),
            "rule_findings": rule_summary,  # NEW
            "model_info": {
                "mode": "cloud" if Config.USE_CLOUD_LLM else "local",
                "llm": Config.get_llm_model(),
                "embedding": Config.EMBEDDING_MODEL,
                "reranker": Config.RERANKER_MODEL,
                "query_rewrite": Config.QUERY_REWRITE_MODE,
                "pipeline": "hybrid-rule-rag",  # NEW
                "rule_engine": "enabled",  # NEW
            },
        })
        
        print(f"[Pipeline] ✅ risk={analysis['risk_level']}  "
              f"conf={analysis['confidence']}  time={elapsed:.1f}s")
        return analysis
    
    def _summarize_rule_results(self, rule_results: List) -> Dict:
        """Summarize rule check results"""
        summary = {
            'total_issues': len(rule_results),
            'critical_count': 0,
            'high_count': 0,
            'medium_count': 0,
            'low_count': 0,
            'legal_violations': [],
            'missing_info': [],
            'calculations': [],
            'all_issues': []
        }
        
        for result in rule_results:
            result_dict = result.to_dict() if hasattr(result, 'to_dict') else result
            
            # Count by severity
            severity = result_dict['severity']
            if severity == 'critical':
                summary['critical_count'] += 1
            elif severity == 'high':
                summary['high_count'] += 1
            elif severity == 'medium':
                summary['medium_count'] += 1
            elif severity == 'low':
                summary['low_count'] += 1
            
            # Categorize by type
            category = result_dict['category']
            if category == 'legal_violation':
                summary['legal_violations'].append(result_dict)
            elif category == 'missing_info':
                summary['missing_info'].append(result_dict)
            elif category == 'calculation_error':
                summary['calculations'].append(result_dict)
            
            summary['all_issues'].append(result_dict)
        
        return summary
    
    def _generate_with_rules(
        self,
        clause_text: str,
        legal_context: str,
        rule_results: List,
        rule_summary: Dict
    ) -> Dict:
        """
        Enhanced LLM generation with rule context
        Guides LLM to respect rule findings
        """
        
        # Build rule context string
        rule_context = self._format_rule_context(rule_results)
        
        # Enhanced prompt with rule constraints
        enhanced_prompt = f"""Phân tích điều khoản hợp đồng lao động sau.

RULE-BASED FINDINGS (ƯU TIÊN CAO - ĐÃ KIỂM TRA TỰ ĐỘNG):
{rule_context}

VĂN BẢN PHÁP LUẬT LIÊN QUAN:
{legal_context}

ĐIỀU KHOẢN CẦN PHÂN TÍCH:
{clause_text}

YÊU CẦU QUAN TRỌNG:
1. ƯU TIÊN TUYỆT ĐỐI: Nếu RULE-BASED FINDINGS cho thấy "✅ PASS" → risk_level PHẢI là "low", risk_score < 0.4
2. Nếu có vấn đề CRITICAL/HIGH → risk_level PHẢI là "high"
3. GIẢI THÍCH NGẮN GỌN (2-3 câu), tập trung vào vấn đề chính
4. CHỈ nêu 1-2 điều luật quan trọng nhất, không liệt kê nhiều
5. Phân loại category: salary | working_hours | termination | probation | data_protection | benefits | other

TRẢ LỜI ĐÚNG FORMAT JSON:
{{
    "risk_level": "low|medium|high",
    "risk_score": 0.0,
    "category": "chọn 1 danh mục phù hợp nhất",
    "explanation": "Giải thích NGẮN GỌN 2-3 câu, nêu vấn đề chính",
    "legal_references": ["Chỉ 1-2 điều luật quan trọng nhất"],
    "recommendations": "Khuyến nghị cụ thể (nếu có vấn đề)"
}}

JSON:"""
        
        system_prompt = (
            "Bạn là chuyên gia pháp lý Việt Nam chuyên phân tích hợp đồng lao động. "
            "Luôn trả lời bằng JSON format chính xác, KHÔNG thêm text ngoài JSON. "
            "TUÂN THỦ TUYỆT ĐỐI kết quả từ RULE-BASED FINDINGS - đây là kết quả kiểm tra tự động đã được xác minh."
        )
        
        # Call LLM directly with enhanced prompt
        try:
            raw = self.llm_client.generate(
                enhanced_prompt,
                system_prompt=system_prompt,
                model=Config.get_llm_model(),
                temperature=0.1,
                max_tokens=1500,
                json_mode=True,
            )
            
            if not raw:
                print(f"[Stage 7] ⚠️ LLM returned empty response")
                return self._fallback_analysis(rule_summary)
            
            # Parse JSON response
            analysis = self._parse_llm_response_v3(raw)
            
            # Adjust risk based on rule findings (CRITICAL)
            analysis = self._adjust_risk_with_rules(analysis, rule_summary)
            
            return analysis
            
        except Exception as e:
            print(f"[Stage 7] ⚠️  LLM error: {e}")
            # Fallback to rule-based analysis only
            return self._fallback_analysis(rule_summary)
    
    def _format_rule_context(self, rule_results: List) -> str:
        """
        Format rule results for LLM context - OPTIMIZED
        Group similar issues and create concise summary
        """
        if not rule_results:
            return "✅ Tất cả kiểm tra tự động đều PASS. Điều khoản tuân thủ các quy định cơ bản."
        
        # Group issues by category and severity
        grouped = {
            'critical': [],
            'high': [],
            'medium': [],
            'low': []
        }
        
        for result in rule_results:
            r = result.to_dict() if hasattr(result, 'to_dict') else result
            if not r['passed']:
                severity = r['severity'].lower()
                grouped[severity].append(r)
        
        # Build concise summary
        lines = []
        
        # Critical issues (most important)
        if grouped['critical']:
            lines.append("🚨 VẤN ĐỀ NGHIÊM TRỌNG:")
            for issue in grouped['critical'][:2]:  # Only show top 2
                lines.append(f"  • {issue['message']}")
            if len(grouped['critical']) > 2:
                lines.append(f"  • ...và {len(grouped['critical']) - 2} vấn đề nghiêm trọng khác")
        
        # High issues
        if grouped['high']:
            lines.append("⚠️ RỦI RO CAO:")
            # Summarize instead of listing all
            count = len(grouped['high'])
            if count == 1:
                lines.append(f"  • {grouped['high'][0]['message']}")
            else:
                # Group by category
                categories = {}
                for issue in grouped['high']:
                    cat = issue.get('category', 'other')
                    if cat not in categories:
                        categories[cat] = []
                    categories[cat].append(issue['message'])
                
                for cat, messages in categories.items():
                    if cat == 'unclear':
                        lines.append(f"  • {len(messages)} điều khoản không rõ ràng/mơ hồ")
                    elif cat == 'legal_violation':
                        lines.append(f"  • {len(messages)} vi phạm pháp luật")
                    else:
                        lines.append(f"  • {len(messages)} vấn đề khác")
        
        # Medium issues (brief mention)
        if grouped['medium']:
            lines.append(f"ℹ️ {len(grouped['medium'])} vấn đề mức trung bình cần xem xét")
        
        # Add one key legal reference if available
        if grouped['critical'] or grouped['high']:
            first_issue = (grouped['critical'] or grouped['high'])[0]
            if first_issue.get('legal_reference'):
                lines.append(f"\n📋 Căn cứ pháp lý: {first_issue['legal_reference']}")
        
        return "\n".join(lines) if lines else "✅ Tất cả kiểm tra tự động đều PASS."
    
    def _parse_llm_response_v3(self, raw: str) -> Dict:
        """Parse LLM JSON response with fallback"""
        if not raw:
            return {"risk_level": "medium", "risk_score": 0.5, "category": "other", 
                    "explanation": "LLM không trả về kết quả", "legal_references": [], 
                    "recommendations": ""}
        
        # Try to extract JSON
        for attempt in [raw, raw[raw.find('{'):raw.rfind('}') + 1]]:
            try:
                d = json.loads(attempt)
                # Validate and normalize
                return {
                    "risk_level": d.get("risk_level", "medium").lower(),
                    "risk_score": max(0.0, min(1.0, float(d.get("risk_score", 0.5)))),
                    "category": d.get("category", "other").lower(),
                    "explanation": d.get("explanation", ""),
                    "legal_references": d.get("legal_references", []),
                    "recommendations": d.get("recommendations", ""),
                }
            except (json.JSONDecodeError, ValueError):
                continue
        
        print(f"[Stage 7] ⚠️ Failed to parse JSON: {raw[:200]}")
        return {"risk_level": "medium", "risk_score": 0.5, "category": "other",
                "explanation": "Không thể phân tích JSON response", "legal_references": [],
                "recommendations": ""}
    
    def _adjust_risk_with_rules(self, analysis: Dict, rule_summary: Dict) -> Dict:
        """
        Adjust AI risk assessment based on rule findings
        Rules have ABSOLUTE priority over AI judgment
        """
        # If NO issues found by rules, force LOW risk
        if rule_summary['total_issues'] == 0:
            analysis['risk_level'] = 'low'
            analysis['risk_score'] = min(analysis.get('risk_score', 0.3), 0.3)
            if not analysis.get('explanation') or 'vi phạm' in analysis.get('explanation', '').lower():
                analysis['explanation'] = 'Điều khoản tuân thủ các quy định pháp luật cơ bản.'
            return analysis
        
        # If rules found critical issues, risk MUST be high
        if rule_summary['critical_count'] > 0:
            analysis['risk_level'] = 'high'
            analysis['risk_score'] = max(analysis.get('risk_score', 0.5), 0.9)
        
        # If rules found high issues, risk at least medium-high
        elif rule_summary['high_count'] > 0:
            analysis['risk_level'] = 'high'
            analysis['risk_score'] = max(analysis.get('risk_score', 0.5), 0.8)
        
        # If rules found medium issues, risk at least medium
        elif rule_summary['medium_count'] > 0:
            if analysis['risk_level'] == 'low':
                analysis['risk_level'] = 'medium'
            analysis['risk_score'] = max(analysis.get('risk_score', 0.5), 0.6)
        
        return analysis
        if rule_summary['total_issues'] > 0:
            analysis['confidence'] = min(analysis.get('confidence', 0.5) + 0.2, 1.0)
        
        return analysis
    
    def _cross_validate_with_rules(self, analysis: Dict, rule_results: List) -> Dict:
        """
        Cross-validate AI analysis with rule findings
        Flag inconsistencies
        """
        warnings = []
        
        # Check if AI missed critical rule findings
        for result in rule_results:
            r = result.to_dict() if hasattr(result, 'to_dict') else result
            if r['severity'] == 'critical' and not r['passed']:
                # Check if AI mentioned this issue
                if r['message'].lower() not in analysis.get('explanation', '').lower():
                    warnings.append(f"AI may have missed: {r['message']}")
        
        if warnings:
            analysis['validation_warnings'] = warnings
        
        return analysis
    
    def _fallback_analysis(self, rule_summary: Dict) -> Dict:
        """Fallback analysis using only rule results when LLM fails"""
        # Determine risk level from rules
        if rule_summary['critical_count'] > 0:
            risk_level = 'high'
            risk_score = 0.9
        elif rule_summary['high_count'] > 0:
            risk_level = 'high'
            risk_score = 0.75
        elif rule_summary['medium_count'] > 0:
            risk_level = 'medium'
            risk_score = 0.5
        else:
            risk_level = 'low'
            risk_score = 0.2
        
        # Build explanation from rules
        explanations = []
        for issue in rule_summary['all_issues']:
            if not issue['passed']:
                explanations.append(issue['message'])
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'explanation': '; '.join(explanations) if explanations else 'Không có vấn đề phát hiện',
            'legal_references': [i.get('legal_reference', '') for i in rule_summary['all_issues'] if i.get('legal_reference')],
            'recommendations': [i.get('recommendation', '') for i in rule_summary['all_issues'] if i.get('recommendation')],
            'confidence': 0.95,  # High confidence in rule-based analysis
            'source': 'rule_engine_only'
        }
    
    def analyze_contract(self, clauses: List[Dict], context: Optional[Dict] = None) -> Dict:
        """
        Analyze entire contract with Rule Engine context
        
        Args:
            clauses: List of clause dicts with 'text', 'number', 'title'
            context: Analysis context (region, industry) for Rule Engine
        
        Returns:
            Contract analysis with risk counts and clause analyses
        """
        print(f"\n{'='*60}")
        print(f"[Pipeline] Contract analysis: {len(clauses)} clauses")
        if context:
            print(f"[Pipeline] Context: {context}")
        print(f"{'='*60}")

        results = []
        counts = {"low": 0, "medium": 0, "high": 0}

        for clause in clauses:
            # Pass context to analyze_clause for Rule Engine
            a = self.analyze_clause(
                clause.get("text", ""),
                clause.get("number", 0),
                context=context  # NEW: Pass context
            )
            a["clause_title"] = clause.get("title", "")
            results.append(a)
            counts[a["risk_level"]] += 1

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
                "pipeline": "Hybrid: Rule Engine + 8-Stage RAG",  # Updated
                "mode": ("cloud (Groq API)" if Config.USE_CLOUD_LLM
                         else "local (Ollama)"),
                "rule_engine": "enabled",  # NEW
                "context": context,  # NEW
                "stages": [
                    "0: Rule-Based Validation (NEW)",  # NEW
                    "1: Data Processing (index-time)",
                    "2: Embedding + FAISS + BM25",
                    "3: Query Rewrite",
                    "4: Hybrid Retrieval (FAISS + BM25 + RRF)",
                    "5: Cross-Encoder Reranker",
                    "6: Context Filter",
                    f"7: LLM Generator ({Config.get_llm_model()}) + Rule Context",
                    "8: Answer Verification + Rule Validation",
                ],
            },
        }


# ==================== FACTORY FUNCTION ====================

def get_ai_service_v3():
    """Factory function to get AI Service v3 instance"""
    return LegalAIServiceV3()


# Backward compatibility
get_ai_service = get_ai_service_v3
