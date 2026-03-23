"""
LegalAI Contract Analyzer - AI Service v2
8-Stage Advanced RAG Pipeline

Architecture:
  ┌─── INDEX TIME (create_vectorstore.py) ───┐
  │  Stage 1: Data Processing                │
  │  Stage 2: Embedding + Build FAISS & BM25 │
  └──────────────────────────────────────────┘

  ┌─── QUERY TIME (this file) ──────────────────────────────────┐
  │  Stage 3: Query Rewrite (template or LLM)                   │
  │      ↓                                                      │
  │  Stage 4: Hybrid Retrieval (FAISS vector + BM25 keyword)    │
  │      ↓        ↘ Reciprocal Rank Fusion                      │
  │  Stage 5: Reranker (Cross-Encoder)                          │
  │      ↓                                                      │
  │  Stage 6: Context Filter (threshold + dedup + truncate)     │
  │      ↓                                                      │
  │  Stage 7: LLM Generator (risk + explanation combined)       │
  │      ↓                                                      │
  │  Stage 8: Answer Verification (reference check + confidence)│
  └─────────────────────────────────────────────────────────────┘

Dual Mode: Ollama (local) / Groq API (cloud)
"""

import os
import json
import re
import pickle
import time
import requests
from typing import Dict, List, Optional, Tuple
from enum import Enum
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


# ==================== CONFIGURATION ====================

class Config:
    """Cấu hình hệ thống - Hỗ trợ Local (Ollama) và Cloud (Groq)"""

    # ── Environment Mode ──
    USE_CLOUD_LLM = os.getenv("USE_CLOUD_LLM", "false").lower() == "true"

    # ── Ollama (local) ──
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "llama3.1:8b")
    OLLAMA_CLASSIFIER_MODEL = os.getenv("OLLAMA_CLASSIFIER_MODEL", "llama3.1:8b")
    OLLAMA_FALLBACK_MODELS = ["qwen3:8b", "qwen2.5:14b-instruct", "llama3.1:8b"]

    # ── Groq (cloud) ──
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    GROQ_LLM_MODEL = os.getenv("GROQ_LLM_MODEL", "llama-3.1-8b-instant")
    GROQ_CLASSIFIER_MODEL = os.getenv("GROQ_CLASSIFIER_MODEL", "llama-3.2-3b-preview")

    @classmethod
    def get_llm_model(cls):
        return cls.GROQ_LLM_MODEL if cls.USE_CLOUD_LLM else cls.OLLAMA_LLM_MODEL

    @classmethod
    def get_classifier_model(cls):
        return cls.GROQ_CLASSIFIER_MODEL if cls.USE_CLOUD_LLM else cls.OLLAMA_CLASSIFIER_MODEL

    # ── Embedding & Reranker (always local) ──
    EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
    
    # Reranker options (configurable via .env):
    # 1. "viranker" - ViRanker (BGE-M3 based, specialized for Vietnamese)
    # 2. "qwen3-0.6b" - Qwen3-Reranker-0.6B (SOTA 2026, multilingual, lightweight)
    # 3. "ms-marco" - MS MARCO MiniLM (default, general purpose)
    RERANKER_TYPE = os.getenv("RERANKER_TYPE", "ms-marco")
    
    _RERANKER_MODELS = {
        "viranker": "bkai-foundation-models/ViRanker",
        "qwen3-0.6b": "Qwen/Qwen3-Reranker-0.6B",
        "ms-marco": "cross-encoder/ms-marco-MiniLM-L-12-v2",
    }
    
    RERANKER_MODEL = _RERANKER_MODELS.get(RERANKER_TYPE, _RERANKER_MODELS["ms-marco"])

    # ── Vector Store paths ──
    VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "../Data/luat_vectorstore")
    LEGAL_DOCS_PATH = "../Data/legal_docs_txt/luat_phap_ly_2026"

    # ── Retrieval tuning ──
    FAISS_TOP_K = 10          # Stage 4: FAISS candidates
    BM25_TOP_K = 10           # Stage 4: BM25 candidates
    RERANK_TOP_K = 5          # Stage 5: keep top-K after rerank
    CONTEXT_MAX_CHUNKS = 3    # Stage 6: final context for LLM
    RERANK_THRESHOLD = 0.05   # Stage 6: minimum rerank score

    # ── Chunk settings (used by create_vectorstore.py) ──
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 100

    # ── Query rewrite mode: "template" (fast) or "llm" (accurate) ──
    QUERY_REWRITE_MODE = os.getenv("QUERY_REWRITE_MODE", "template")

    @classmethod
    def print_config(cls):
        mode = "☁️  CLOUD (Groq)" if cls.USE_CLOUD_LLM else "🖥️  LOCAL (Ollama)"
        reranker_name = {
            "viranker": "ViRanker (Vietnamese-specialized)",
            "qwen3-0.6b": "Qwen3-Reranker-0.6B (SOTA 2026)",
            "ms-marco": "MS MARCO MiniLM (default)"
        }.get(cls.RERANKER_TYPE, cls.RERANKER_TYPE)
        
        print(f"\n{'='*60}")
        print(f"⚙️  CONFIG — {mode}")
        print(f"{'='*60}")
        print(f"  LLM Model      : {cls.get_llm_model()}")
        print(f"  Embedding      : {cls.EMBEDDING_MODEL}")
        print(f"  Reranker       : {reranker_name}")
        print(f"  Query Rewrite  : {cls.QUERY_REWRITE_MODE}")
        print(f"  Retrieval      : FAISS-{cls.FAISS_TOP_K} + BM25-{cls.BM25_TOP_K}"
              f" → Rerank-{cls.RERANK_TOP_K} → Context-{cls.CONTEXT_MAX_CHUNKS}")
        if cls.USE_CLOUD_LLM:
            hint = f"***{cls.GROQ_API_KEY[-4:]}" if cls.GROQ_API_KEY else "NOT SET!"
            print(f"  Groq API Key   : {hint}")
        print(f"{'='*60}\n")


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Vietnamese stopwords for BM25 tokenizer (shared with create_vectorstore.py)
_VN_STOPWORDS = {
    "của", "và", "các", "có", "được", "trong", "là", "cho", "với", "theo",
    "này", "đó", "từ", "một", "những", "không", "về", "như", "đã", "hoặc",
    "tại", "khi", "đến", "bởi", "sẽ", "do", "nếu", "thì", "mà", "cũng",
    "để", "bị", "đều", "còn", "vào", "ra", "lên", "xuống", "hay", "nhưng",
    "vì", "nên", "sau", "trước", "trên", "dưới", "giữa", "qua", "lại",
    "rất", "đây", "đấy", "đang", "rồi", "lắm", "ở", "chỉ", "phải",
    "thế", "ai", "gì", "đâu", "nào", "bao", "nhiêu", "cùng", "bằng",
    "mỗi", "tất", "cả", "riêng", "chung", "nữa", "khác",
}


def _tokenize_vietnamese(text: str) -> List[str]:
    """Simple Vietnamese tokenizer for BM25 (lowercase + strip punctuation + remove stopwords)."""
    text = text.lower()
    text = re.sub(
        r'[^\w\sàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗ'
        r'ơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]',
        ' ', text,
    )
    return [t for t in text.split() if t not in _VN_STOPWORDS and len(t) > 1]


# ==================== SHARED: LLM CLIENT ====================

class LLMClient:
    """
    Unified LLM caller for Ollama (local) and Groq (cloud).
    Used by Stage 3 (QueryRewriter) and Stage 7 (LLMGenerator).
    """

    def __init__(self):
        self.use_cloud = Config.USE_CLOUD_LLM

    def generate(self, prompt: str, *,
                 system_prompt: str = None,
                 model: str = None,
                 temperature: float = 0.1,
                 max_tokens: int = 2000,
                 json_mode: bool = False) -> str:
        """Generate a response. Automatically routes to Ollama or Groq."""
        model = model or Config.get_llm_model()
        if self.use_cloud:
            return self._groq(prompt, system_prompt, model, temperature, max_tokens, json_mode)
        return self._ollama(prompt, system_prompt, model, temperature, json_mode)

    # ── Ollama ──
    def _ollama(self, prompt, system_prompt, model, temperature, json_mode) -> str:
        models_to_try = [model] + [m for m in Config.OLLAMA_FALLBACK_MODELS if m != model]
        for m in models_to_try:
            result = self._ollama_call(prompt, system_prompt, m, temperature, json_mode)
            if result:
                return result
        print(f"[LLM] ❌ All Ollama models failed")
        return ""

    def _ollama_call(self, prompt, system_prompt, model, temperature, json_mode) -> str:
        try:
            # Use /api/chat for system prompt support
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": 2000},
            }
            if json_mode:
                payload["format"] = "json"
            resp = requests.post(
                f"{Config.OLLAMA_BASE_URL}/api/chat",
                json=payload, timeout=180,
            )
            if resp.status_code == 200:
                content = resp.json().get("message", {}).get("content", "")
                if content.strip():
                    return content
                print(f"[LLM] ⚠️ Ollama {model} returned empty")
                return ""
            print(f"[LLM] ⚠️ Ollama {model} → {resp.status_code}")
            return ""
        except requests.exceptions.Timeout:
            print(f"[LLM] ⚠️ Ollama {model} timeout (180s)")
            return ""
        except Exception as e:
            print(f"[LLM] ⚠️ Ollama {model} error: {e}")
            return ""

    # ── Groq ──
    def _groq(self, prompt, system_prompt, model, temperature, max_tokens, json_mode) -> str:
        """Call Groq API with retry logic and better error handling"""
        max_retries = 3
        retry_delay = 2  # seconds
        
        for attempt in range(max_retries):
            try:
                msgs = []
                if system_prompt:
                    msgs.append({"role": "system", "content": system_prompt})
                msgs.append({"role": "user", "content": prompt})
                payload = {
                    "model": model,
                    "messages": msgs,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                }
                if json_mode:
                    payload["response_format"] = {"type": "json_object"}
                
                resp = requests.post(
                    Config.GROQ_API_URL,
                    headers={
                        "Authorization": f"Bearer {Config.GROQ_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json=payload, 
                    timeout=120,  # Increased from 60s to 120s
                )
                
                if resp.status_code == 200:
                    content = resp.json()["choices"][0]["message"]["content"]
                    if content.strip():
                        return content
                    print(f"[LLM] ⚠️ Groq returned empty content")
                    return ""
                
                # Handle rate limit (429) - retry with backoff
                if resp.status_code == 429:
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (attempt + 1)
                        print(f"[LLM] ⚠️ Groq rate limit, retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                        time.sleep(wait_time)
                        continue
                    else:
                        print(f"[LLM] ❌ Groq rate limit exceeded after {max_retries} attempts")
                        return ""
                
                # Handle other errors
                print(f"[LLM] ❌ Groq {resp.status_code}: {resp.text[:200]}")
                
                # Retry on 5xx errors
                if resp.status_code >= 500 and attempt < max_retries - 1:
                    print(f"[LLM] ⚠️ Server error, retrying... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(retry_delay)
                    continue
                    
                return ""
                
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    print(f"[LLM] ⚠️ Groq timeout (120s), retrying... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(retry_delay)
                    continue
                else:
                    print(f"[LLM] ❌ Groq timeout after {max_retries} attempts")
                    return ""
                    
            except requests.exceptions.RequestException as e:
                print(f"[LLM] ❌ Groq network error: {e}")
                if attempt < max_retries - 1:
                    print(f"[LLM] ⚠️ Retrying... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(retry_delay)
                    continue
                return ""
                
            except Exception as e:
                print(f"[LLM] ❌ Groq unexpected error: {e}")
                return ""
        
        return ""


# ==================== STAGE 2: EMBEDDING STORE ====================

class EmbeddingStore:
    """
    Stage 2 — Manage FAISS (semantic) + BM25 (keyword) indexes.
    Lazy-loaded at query time; built offline by create_vectorstore.py.
    """

    def __init__(self):
        self._faiss = None
        self._bm25_data = None
        self._embeddings = None
        print("[Stage 2] EmbeddingStore initialized")

    # ── lazy loaders ──

    def _load_embeddings(self):
        if self._embeddings is None:
            try:
                from langchain_community.embeddings import HuggingFaceEmbeddings
                self._embeddings = HuggingFaceEmbeddings(
                    model_name=Config.EMBEDDING_MODEL,
                    model_kwargs={"device": "cpu"},
                    encode_kwargs={"normalize_embeddings": True},
                )
                print(f"[Stage 2] ✅ Embedding loaded: {Config.EMBEDDING_MODEL}")
            except Exception as e:
                print(f"[Stage 2] ❌ Embedding error: {e}")
        return self._embeddings

    def _load_faiss(self):
        if self._faiss is None:
            try:
                from langchain_community.vectorstores import FAISS
                emb = self._load_embeddings()
                if emb and os.path.exists(Config.VECTOR_STORE_PATH):
                    self._faiss = FAISS.load_local(
                        Config.VECTOR_STORE_PATH, emb,
                        allow_dangerous_deserialization=True,
                    )
                    print(f"[Stage 2] ✅ FAISS loaded from {Config.VECTOR_STORE_PATH}")
                else:
                    print(f"[Stage 2] ⚠️ FAISS not found at {Config.VECTOR_STORE_PATH}")
            except Exception as e:
                print(f"[Stage 2] ❌ FAISS error: {e}")
        return self._faiss

    def _load_bm25(self):
        if self._bm25_data is None:
            bm25_path = os.path.join(Config.VECTOR_STORE_PATH, "bm25_data.pkl")
            if os.path.exists(bm25_path):
                try:
                    with open(bm25_path, "rb") as f:
                        self._bm25_data = pickle.load(f)
                    n = len(self._bm25_data["chunks"])
                    print(f"[Stage 2] ✅ BM25 loaded ({n} chunks)")
                except Exception as e:
                    print(f"[Stage 2] ❌ BM25 error: {e}")
            else:
                print(f"[Stage 2] ⚠️ BM25 not found at {bm25_path}")
        return self._bm25_data

    # ── search interfaces ──

    def faiss_search(self, query: str, top_k: int = None) -> List[Dict]:
        """Semantic vector search via FAISS."""
        top_k = top_k or Config.FAISS_TOP_K
        faiss_store = self._load_faiss()
        if faiss_store is None:
            return []
        try:
            # E5 models require "query: " prefix for search queries
            search_query = f"query: {query}" if "e5" in Config.EMBEDDING_MODEL.lower() else query
            results = faiss_store.similarity_search_with_score(search_query, k=top_k)
            is_e5 = "e5" in Config.EMBEDDING_MODEL.lower()
            return [
                {"content": doc.page_content.removeprefix("passage: ") if is_e5 else doc.page_content,
                 "metadata": doc.metadata,
                 "score": float(score), "source_index": "faiss"}
                for doc, score in results
            ]
        except Exception as e:
            print(f"[Stage 2] ❌ FAISS search error: {e}")
            return []

    def bm25_search(self, query: str, top_k: int = None) -> List[Dict]:
        """Keyword search via BM25."""
        top_k = top_k or Config.BM25_TOP_K
        bm25_data = self._load_bm25()
        if bm25_data is None:
            return []
        try:
            tokens = _tokenize_vietnamese(query)
            bm25 = bm25_data["bm25"]
            chunks = bm25_data["chunks"]
            scores = bm25.get_scores(tokens)
            ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
            return [
                {"content": chunks[i]["content"], "metadata": chunks[i]["metadata"],
                 "score": float(scores[i]), "source_index": "bm25"}
                for i in ranked if scores[i] > 0
            ]
        except Exception as e:
            print(f"[Stage 2] ❌ BM25 search error: {e}")
            return []

    @property
    def is_available(self) -> bool:
        return (self._load_faiss() is not None) or (self._load_bm25() is not None)
    
    @property
    def status_detail(self) -> Dict:
        """Get detailed status of both indexes."""
        return {
            "faiss": "ready" if self._load_faiss() is not None else "not_available",
            "bm25": "ready" if self._load_bm25() is not None else "not_available",
            "overall": self.is_available
        }


# ==================== STAGE 3: QUERY REWRITER ====================

class QueryRewriter:
    """
    Stage 3 — Rewrite raw clause text into optimized search queries.
    - "template" mode: fast, rule-based (0 LLM calls)
    - "llm" mode: accurate, uses classifier model (1 LLM call)
    """

    # Pattern → expansion mapping for Vietnamese labor law
    _TERM_PATTERNS = [
        (r'thử\s*việc', 'thử việc thời gian thử việc mức lương thử việc Điều 25 26'),
        (r'lương|tiền\s*lương|mức\s*lương', 'tiền lương mức lương tối thiểu trả lương Điều 90 91 95'),
        (r'nghỉ\s*phép|nghỉ\s*hàng\s*năm', 'nghỉ phép năm nghỉ lễ nghỉ ốm Điều 113 114 115'),
        (r'chấm\s*dứt|sa\s*thải|đơn\s*phương', 'chấm dứt hợp đồng đơn phương sa thải Điều 34 35 36 38 39'),
        (r'bảo\s*hiểm', 'bảo hiểm xã hội bảo hiểm y tế bảo hiểm thất nghiệp Điều 168'),
        (r'giờ\s*làm|thời\s*giờ|làm\s*thêm', 'thời giờ làm việc làm thêm giờ nghỉ ngơi Điều 105 107 108'),
        (r'kỷ\s*luật|xử\s*lý\s*vi\s*phạm', 'kỷ luật lao động xử lý vi phạm Điều 117 122 124 125'),
        (r'bồi\s*thường|thiệt\s*hại', 'bồi thường thiệt hại trách nhiệm vật chất Điều 129 130'),
        (r'dữ\s*liệu.*cá\s*nhân|thông\s*tin.*cá\s*nhân|bảo\s*vệ.*dữ\s*liệu',
         'bảo vệ dữ liệu cá nhân quyền chủ thể dữ liệu xử lý dữ liệu PDPD'),
        (r'đào\s*tạo|học\s*nghề', 'đào tạo nghề cam kết sau đào tạo chi phí đào tạo Điều 62'),
        (r'hợp\s*đồng\s*lao\s*động', 'hợp đồng lao động nội dung hình thức loại Điều 13 14 20 21'),
    ]

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
        self.mode = Config.QUERY_REWRITE_MODE
        print(f"[Stage 3] QueryRewriter initialized (mode={self.mode})")

    def rewrite(self, clause_text: str) -> List[str]:
        """Return 2 queries: [semantic_query, keyword_query]."""
        if self.mode == "llm":
            return self._llm_rewrite(clause_text)
        return self._template_rewrite(clause_text)

    def _template_rewrite(self, clause_text: str) -> List[str]:
        queries = []
        # Q1: semantic — first 300 chars of clause (good for FAISS)
        queries.append(clause_text[:300])
        # Q2: keyword — expanded legal terms (good for BM25)
        keywords = []
        lower = clause_text.lower()
        for pattern, expansion in self._TERM_PATTERNS:
            if re.search(pattern, lower):
                keywords.append(expansion)
        if keywords:
            queries.append(" ".join(keywords))
        else:
            first_sent = re.split(r'[.;]', clause_text)[0]
            queries.append(first_sent)
        return queries

    def _llm_rewrite(self, clause_text: str) -> List[str]:
        prompt = (
            "Từ điều khoản hợp đồng lao động sau, tạo 2 câu truy vấn tìm kiếm "
            "văn bản pháp luật Việt Nam liên quan.\n\n"
            f"ĐIỀU KHOẢN: {clause_text[:500]}\n\n"
            'Trả lời JSON: {"queries": ["câu semantic", "câu keyword pháp lý"]}\nJSON:'
        )
        resp = self.llm.generate(
            prompt, model=Config.get_classifier_model(),
            temperature=0.0, max_tokens=200, json_mode=True,
        )
        try:
            data = json.loads(resp)
            qs = data.get("queries", [])
            if qs:
                return qs[:2]
        except (json.JSONDecodeError, KeyError):
            pass
        return self._template_rewrite(clause_text)


# ==================== STAGE 4: HYBRID RETRIEVER ====================

class HybridRetriever:
    """
    Stage 4 — FAISS (semantic) + BM25 (keyword) search combined via
    Reciprocal Rank Fusion (RRF).
    """

    def __init__(self, store: EmbeddingStore, rewriter: QueryRewriter):
        self.store = store
        self.rewriter = rewriter
        print("[Stage 4] HybridRetriever initialized (FAISS + BM25 + RRF)")

    def retrieve(self, clause_text: str) -> List[Dict]:
        """Full pipeline: rewrite → FAISS + BM25 → RRF merge."""
        queries = self.rewriter.rewrite(clause_text)
        sem_query = queries[0] if queries else clause_text[:300]
        kw_query = queries[1] if len(queries) > 1 else clause_text[:200]

        faiss_hits = self.store.faiss_search(sem_query, Config.FAISS_TOP_K)
        bm25_hits = self.store.bm25_search(kw_query, Config.BM25_TOP_K)

        merged = self._rrf_fusion(faiss_hits, bm25_hits)
        print(f"[Stage 4] FAISS={len(faiss_hits)} + BM25={len(bm25_hits)} → RRF={len(merged)}")
        return merged

    @staticmethod
    def _rrf_fusion(list_a: List[Dict], list_b: List[Dict], k: int = 60) -> List[Dict]:
        """Reciprocal Rank Fusion — combine two ranked lists."""
        scores: Dict[str, float] = {}
        doc_map: Dict[str, Dict] = {}
        sources_map: Dict[str, List[str]] = {}

        for rank, doc in enumerate(list_a):
            key = doc["content"][:200]
            scores[key] = scores.get(key, 0) + 1.0 / (k + rank + 1)
            doc_map[key] = doc
            sources_map.setdefault(key, []).append("faiss")

        for rank, doc in enumerate(list_b):
            key = doc["content"][:200]
            scores[key] = scores.get(key, 0) + 1.0 / (k + rank + 1)
            if key not in doc_map:
                doc_map[key] = doc
            sources_map.setdefault(key, []).append("bm25")

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        results = []
        for key, rrf_score in ranked:
            d = doc_map[key].copy()
            d["rrf_score"] = round(rrf_score, 6)
            d["retrieval_sources"] = list(set(sources_map.get(key, [])))
            results.append(d)
        return results


# ==================== STAGE 5: DOCUMENT RERANKER ====================

class DocumentReranker:
    """
    Stage 5 — Cross-Encoder reranking with multiple model options:
    - ViRanker: Vietnamese-specialized (BGE-M3 based)
    - Qwen3-Reranker-0.6B: SOTA 2026, multilingual, lightweight
    - MS MARCO MiniLM: Default general-purpose model
    
    Scores each (query, doc) pair for precise relevance.
    """

    def __init__(self):
        self._model = None
        self.model_type = Config.RERANKER_TYPE
        self.model_name = Config.RERANKER_MODEL
        print(f"[Stage 5] Reranker initialized: {self.model_name} (type={self.model_type})")

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import CrossEncoder
                print(f"[Stage 5] Loading reranker: {self.model_name}...")
                self._model = CrossEncoder(self.model_name)
                print(f"[Stage 5] ✅ Reranker loaded successfully")
            except Exception as e:
                print(f"[Stage 5] ⚠️ Reranker load failed: {e}")
                print(f"[Stage 5] Falling back to no reranking (will use RRF scores)")
                self._model = "FAILED"
        return self._model if self._model != "FAILED" else None

    def rerank(self, query: str, documents: List[Dict],
               top_k: int = None) -> List[Dict]:
        top_k = top_k or Config.RERANK_TOP_K
        if not documents:
            return []
        
        model = self._load()
        if model is None:
            # Fallback: use RRF scores if reranker failed to load
            print(f"[Stage 5] ⚠️ Using RRF scores (reranker unavailable)")
            sorted_docs = sorted(documents, 
                               key=lambda x: x.get("rrf_score", 0), 
                               reverse=True)
            return sorted_docs[:top_k]
        
        try:
            # Prepare pairs for reranking
            pairs = [[query, d["content"]] for d in documents]
            
            # Get reranking scores
            scores = model.predict(pairs)
            
            # Attach scores to documents
            for doc, s in zip(documents, scores):
                doc["rerank_score"] = float(s)
            
            # Sort by rerank score
            reranked = sorted(documents, key=lambda x: x["rerank_score"], reverse=True)
            
            best_score = reranked[0]['rerank_score'] if reranked else 0
            print(f"[Stage 5] ✅ Reranked {len(documents)} → top-{top_k} "
                  f"(best={best_score:.3f}, model={self.model_type})")
            
            return reranked[:top_k]
            
        except Exception as e:
            print(f"[Stage 5] ⚠️ Rerank error: {e}")
            print(f"[Stage 5] Falling back to RRF scores")
            sorted_docs = sorted(documents, 
                               key=lambda x: x.get("rrf_score", 0), 
                               reverse=True)
            return sorted_docs[:top_k]


# ==================== STAGE 6: CONTEXT FILTER ====================

class ContextFilter:
    """
    Stage 6 — Post-rerank filtering:
      1. Threshold filter (remove low-score docs)
      2. Deduplicate overlapping chunks
      3. Truncate to max context window
    """

    def __init__(self):
        print("[Stage 6] ContextFilter initialized")

    def filter(self, documents: List[Dict],
               max_chunks: int = None) -> List[Dict]:
        max_chunks = max_chunks or Config.CONTEXT_MAX_CHUNKS
        if not documents:
            return []

        # 1) Threshold
        threshold = Config.RERANK_THRESHOLD
        above = [d for d in documents
                 if d.get("rerank_score", d.get("rrf_score", 0)) >= threshold]
        if not above:
            above = documents[:1]  # keep at least 1

        # 2) Deduplicate (by first 120 chars of content)
        seen = set()
        deduped = []
        for d in above:
            key = d["content"][:120].strip()
            if key not in seen:
                seen.add(key)
                deduped.append(d)

        # 3) Truncate
        result = deduped[:max_chunks]
        print(f"[Stage 6] Filter: {len(documents)} → thresh={len(above)}"
              f" → dedup={len(deduped)} → final={len(result)}")
        return result

    @staticmethod
    def format_context(documents: List[Dict]) -> str:
        """Format filtered docs into a context string for the LLM prompt."""
        if not documents:
            return "Không tìm thấy văn bản pháp luật liên quan trong cơ sở dữ liệu."
        parts = []
        for i, d in enumerate(documents, 1):
            src = d.get("metadata", {}).get("source", "?")
            dieu = d.get("metadata", {}).get("dieu", "")
            dieu_tag = f" — Điều {dieu}" if dieu else ""
            via = "+".join(d.get("retrieval_sources", []))
            parts.append(f"[{i}] {src}{dieu_tag} [{via}]\n{d['content']}")
        return "\n\n---\n\n".join(parts)


# ==================== STAGE 7: LLM GENERATOR ====================

class LLMGenerator:
    """
    Stage 7 — Generate combined analysis in a SINGLE LLM call:
      risk_level + risk_score + category + explanation + legal_references + recommendations
    """

    _SYSTEM = (
        "Bạn là chuyên gia pháp lý Việt Nam chuyên phân tích hợp đồng lao động. "
        "Luôn trả lời bằng JSON format chính xác, KHÔNG thêm text ngoài JSON. "
        "Phân tích RẤT KỸ từng con số, tỷ lệ phần trăm, thời hạn trong điều khoản và SO SÁNH với quy định pháp luật."
    )

    _PROMPT = """Phân tích điều khoản hợp đồng lao động sau. SO SÁNH CỤ THỂ từng nội dung với quy định pháp luật được cung cấp bên dưới.

ĐIỀU KHOẢN CẦN PHÂN TÍCH:
{clause}

VĂN BẢN PHÁP LUẬT LIÊN QUAN:
{context}

HƯỚNG DẪN ĐÁNH GIÁ:
1. Xác định TỪNG yếu tố trong điều khoản (thời gian, tỷ lệ lương, điều kiện...)
2. Tìm điều luật tương ứng trong VĂN BẢN PHÁP LUẬT ở trên
3. SO SÁNH cụ thể: con số trong hợp đồng vs con số luật quy định
4. Nếu hợp đồng vi phạm BẤT KỲ quy định nào → risk_level="high"

TIÊU CHÍ RỦI RO:
- HIGH (risk_score 0.7-1.0): Vi phạm pháp luật rõ ràng (ví dụ: lương thử việc < 85%, thời gian thử việc vượt quá quy định, thiếu điều khoản bắt buộc)
- MEDIUM (risk_score 0.4-0.69): Thiếu rõ ràng, có thể gây bất lợi, cần bổ sung thêm
- LOW (risk_score 0.0-0.39): Hợp pháp, đầy đủ, công bằng cho các bên

DANH MỤC (chọn CHÍNH XÁC 1): salary | working_hours | termination | probation | data_protection | benefits | other

TRẢ LỜI ĐÚNG FORMAT JSON:
{{
    "risk_level": "low|medium|high",
    "risk_score": 0.0,
    "category": "chọn 1 danh mục phù hợp nhất",
    "explanation": "Giải thích 3-5 câu. Viện dẫn CỤ THỂ Điều X từ context. SO SÁNH số liệu hợp đồng vs luật quy định.",
    "legal_references": ["Điều X Bộ luật Lao động 2019"],
    "recommendations": "Khuyến nghị sửa đổi cụ thể nếu có rủi ro, nêu rõ cần sửa thành gì"
}}

JSON:"""

    _VALID_CATEGORIES = {
        "salary", "working_hours", "termination", "probation",
        "data_protection", "benefits", "other",
    }

    def __init__(self, llm: LLMClient):
        self.llm = llm
        print(f"[Stage 7] LLMGenerator initialized ({Config.get_llm_model()})")

    def generate(self, clause_text: str, context: str) -> Dict:
        """Generate analysis with improved error handling"""
        prompt = self._PROMPT.format(
            clause=clause_text[:1500],
            context=context[:3000],
        )
        
        try:
            raw = self.llm.generate(
                prompt,
                system_prompt=self._SYSTEM,
                model=Config.get_llm_model(),
                temperature=0.1,
                max_tokens=1500,
                json_mode=True,
            )
            
            if not raw:
                print(f"[Stage 7] ⚠️ LLM returned empty response")
                return self._fallback(error_type="empty_response")
                
            return self._parse(raw)
            
        except Exception as e:
            print(f"[Stage 7] ❌ LLM generation error: {e}")
            return self._fallback(error_type="exception", error_msg=str(e))

    def _parse(self, raw: str) -> Dict:
        if not raw:
            return self._fallback(error_type="empty_response")

        # try direct JSON parse
        for attempt in [raw, raw[raw.find('{'):raw.rfind('}') + 1]]:
            try:
                d = json.loads(attempt)
                return self._validate(d)
            except (json.JSONDecodeError, ValueError):
                continue
        
        print(f"[Stage 7] ⚠️ Failed to parse JSON, raw response: {raw[:200]}")
        return self._fallback(error_type="parse_error", raw_response=raw[:500])

    def _validate(self, d: Dict) -> Dict:
        rl = d.get("risk_level", "medium").lower()
        if rl not in ("low", "medium", "high"):
            rl = "medium"
        rs = max(0.0, min(1.0, float(d.get("risk_score", 0.5))))
        cat = d.get("category", "other").lower()
        if cat not in self._VALID_CATEGORIES:
            cat = "other"
        return {
            "risk_level": rl,
            "risk_score": rs,
            "category": cat,
            "explanation": d.get("explanation", ""),
            "legal_references": d.get("legal_references", []),
            "recommendations": d.get("recommendations", ""),
            "is_fallback": False,
        }

    @staticmethod
    def _fallback(error_type: str = "unknown", error_msg: str = "", raw_response: str = "") -> Dict:
        """Enhanced fallback with error details"""
        error_messages = {
            "empty_response": "LLM không trả về kết quả (có thể do timeout hoặc rate limit)",
            "parse_error": "LLM trả về dữ liệu không hợp lệ (không phải JSON)",
            "exception": f"Lỗi khi gọi LLM: {error_msg}",
            "timeout": "LLM timeout - điều khoản quá phức tạp hoặc context quá dài",
            "rate_limit": "API rate limit - vui lòng thử lại sau",
            "unknown": "Không thể phân tích - lỗi không xác định",
        }
        
        explanation = error_messages.get(error_type, error_messages["unknown"])
        
        if raw_response:
            explanation += f"\n\nDữ liệu thô: {raw_response[:200]}..."
        
        return {
            "risk_level": "medium",
            "risk_score": 0.5,
            "category": "other",
            "explanation": explanation,
            "legal_references": [],
            "recommendations": "Cần xem xét thủ công. Vui lòng thử phân tích lại hoặc liên hệ admin.",
            "is_fallback": True,
            "error_type": error_type,
        }


# ==================== STAGE 8: ANSWER VERIFIER ====================

class AnswerVerifier:
    """
    Stage 8 — Post-generation verification (rule-based, no LLM call):
      1. Check cited legal references against retrieved context
      2. Calculate confidence score
      3. Flag potential hallucinations
    """

    def __init__(self):
        print("[Stage 8] AnswerVerifier initialized")

    def verify(self, analysis: Dict, context_docs: List[Dict]) -> Dict:
        refs = self._verify_references(
            analysis.get("legal_references", []), context_docs,
        )
        conf = self._confidence(analysis, context_docs, refs)

        analysis["confidence"] = conf
        analysis["verified_references"] = refs["verified"]
        analysis["unverified_references"] = refs["unverified"]
        analysis["retrieval_quality"] = (
            "good" if len(context_docs) >= 2
            else ("partial" if context_docs else "none")
        )
        
        # Warning messages
        if not context_docs:
            analysis["warning"] = "⚠️ Phân tích không có context pháp luật - độ chính xác thấp. VectorStore có thể chưa được tạo."
        elif conf < 0.3:
            analysis["warning"] = "⚠️ Độ tin cậy thấp — cần xem xét thủ công"
        
        return analysis

    # ── reference checking ──

    @staticmethod
    def _verify_references(references: List[str],
                           context_docs: List[Dict]) -> Dict:
        if not references or not context_docs:
            return {"verified": [], "unverified": references or []}

        ctx = " ".join(d["content"] for d in context_docs).lower()
        verified, unverified = [], []

        for ref in references:
            m = re.search(r'[Đđ]iều\s+(\d+)', ref)
            if m and re.search(rf'điều\s+{m.group(1)}\b', ctx):
                verified.append(ref)
                continue
            # keyword match fallback
            kws = [w for w in ref.lower().split() if len(w) > 2]
            hits = sum(1 for w in kws if w in ctx)
            if kws and hits >= len(kws) * 0.5:
                verified.append(ref)
            else:
                unverified.append(f"⚠️ {ref}")

        return {"verified": verified, "unverified": unverified}

    # ── confidence scoring ──

    @staticmethod
    def _confidence(analysis: Dict, docs: List[Dict], refs: Dict) -> float:
        score = 0.0
        # Context quality (0–0.30)
        score += min(0.30, len(docs) * 0.10)
        # Reference verification (0–0.30)
        total = len(refs["verified"]) + len(refs["unverified"])
        if total:
            score += 0.30 * (len(refs["verified"]) / total)
        # Explanation depth (0–0.20)
        expl = analysis.get("explanation", "")
        if len(expl) > 100:
            score += 0.10
        if len(expl) > 200:
            score += 0.10
        # Not a fallback (0–0.20)
        if not analysis.get("is_fallback", False):
            score += 0.20
        return round(min(1.0, score), 2)


# ==================== MAIN PIPELINE ====================

class LegalAIService:
    """
    Orchestrates the 8-Stage RAG Pipeline.

    Per-clause flow:
        clause → Stage 3 (QueryRewrite) → Stage 4 (HybridRetrieval)
        → Stage 5 (Rerank) → Stage 6 (ContextFilter)
        → Stage 7 (LLMGenerator) → Stage 8 (AnswerVerifier)
    """

    def __init__(self):
        print("\n" + "=" * 60)
        print("🚀 LEGALAI SERVICE — 8-STAGE RAG PIPELINE")
        print("=" * 60)
        Config.print_config()
        
        # Check vectorstore availability on startup
        self._check_vectorstore_status()

        self.llm_client = LLMClient()
        self.embedding_store = EmbeddingStore()                            # Stage 2
        self.query_rewriter = QueryRewriter(self.llm_client)              # Stage 3
        self.hybrid_retriever = HybridRetriever(                          # Stage 4
            self.embedding_store, self.query_rewriter)
        self.reranker = DocumentReranker()                                # Stage 5
        self.context_filter = ContextFilter()                             # Stage 6
        self.llm_generator = LLMGenerator(self.llm_client)               # Stage 7
        self.answer_verifier = AnswerVerifier()                           # Stage 8

        # backward-compatible attributes (used by main.py health endpoint)
        self.model = Config.get_llm_model()
        self.base_url = (Config.GROQ_API_URL if Config.USE_CLOUD_LLM
                         else Config.OLLAMA_BASE_URL)

        print("\n" + "=" * 60)
        print("✅ LEGALAI SERVICE READY — 8 Stages")
        print("=" * 60 + "\n")
    
    def _check_vectorstore_status(self):
        """Check vectorstore on startup and show warnings if issues found."""
        vs_path = Path(Config.VECTOR_STORE_PATH)
        
        if not vs_path.exists():
            print("\n" + "⚠️ " * 20)
            print("⚠️  WARNING: VectorStore NOT FOUND!")
            print(f"⚠️  Path: {vs_path.resolve()}")
            print("⚠️  RAG will run WITHOUT legal context!")
            print("⚠️  To fix: Run 'python create_vectorstore.py' in backend/")
            print("⚠️ " * 20 + "\n")
            return
        
        faiss_file = vs_path / "index.faiss"
        bm25_file = vs_path / "bm25_data.pkl"
        
        if not faiss_file.exists():
            print(f"⚠️  WARNING: FAISS index missing at {faiss_file}")
        if not bm25_file.exists():
            print(f"⚠️  WARNING: BM25 index missing at {bm25_file}")
        
        # Show metadata if available
        meta_file = vs_path / "metadata.json"
        if meta_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                print(f"📊 VectorStore: {meta.get('total_chunks', 0)} chunks, "
                      f"created {meta.get('created_at', 'unknown')}")
            except Exception:
                pass
    
    @staticmethod
    def ensure_vectorstore() -> Dict:
        """
        Ensure vectorstore exists. If not, attempt to create it.
        Returns status dict with success/error info.
        """
        vs_path = Path(Config.VECTOR_STORE_PATH)
        
        if vs_path.exists() and (vs_path / "index.faiss").exists():
            return {
                "success": True,
                "message": "VectorStore already exists",
                "action": "none"
            }
        
        print("[Auto-Recovery] VectorStore missing - attempting to create...")
        
        try:
            import subprocess
            result = subprocess.run(
                ["python", "create_vectorstore.py"],
                cwd="backend",
                capture_output=True,
                text=True,
                timeout=600  # 10 minutes max
            )
            
            if result.returncode == 0 and (vs_path / "index.faiss").exists():
                return {
                    "success": True,
                    "message": "VectorStore created successfully",
                    "action": "created",
                    "output": result.stdout[-500:]  # Last 500 chars
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to create VectorStore",
                    "action": "failed",
                    "error": result.stderr[-500:]
                }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": "VectorStore creation timeout (>10 min)",
                "action": "timeout"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error creating VectorStore: {str(e)}",
                "action": "error"
            }


    # ── single clause ──

    def analyze_clause(self, clause_text: str, clause_number: int = 0) -> Dict:
        """Analyze one clause through the full 8-stage pipeline."""
        t0 = time.time()
        print(f"\n{'─'*50}")
        print(f"[Pipeline] Clause #{clause_number}")

        # Stage 4: Hybrid Retrieval (internally calls Stage 3: QueryRewrite)
        retrieved = self.hybrid_retriever.retrieve(clause_text)

        # Stage 5: Reranker
        reranked = self.reranker.rerank(clause_text, retrieved)

        # Stage 6: Context Filter
        filtered = self.context_filter.filter(reranked)
        context_str = ContextFilter.format_context(filtered)

        # Stage 7: LLM Generator (single call: risk + explanation)
        analysis = self.llm_generator.generate(clause_text, context_str)

        # Stage 8: Answer Verification
        analysis = self.answer_verifier.verify(analysis, filtered)

        # Enrich
        elapsed = time.time() - t0
        analysis.update({
            "clause_number": clause_number,
            "clause_text": clause_text,
            "retrieved_docs_count": len(filtered),
            "pipeline_time_ms": int(elapsed * 1000),
            "model_info": {
                "mode": "cloud" if Config.USE_CLOUD_LLM else "local",
                "llm": Config.get_llm_model(),
                "embedding": Config.EMBEDDING_MODEL,
                "reranker": Config.RERANKER_MODEL,
                "query_rewrite": Config.QUERY_REWRITE_MODE,
                "pipeline": "8-stage-rag",
            },
        })

        print(f"[Pipeline] ✅ risk={analysis['risk_level']}  "
              f"conf={analysis['confidence']}  time={elapsed:.1f}s")
        return analysis

    # ── full contract (backward-compatible API) ──

    def analyze_contract(self, clauses: List[Dict]) -> Dict:
        """Analyze entire contract. Returns same structure as v1 for main.py compat."""
        print(f"\n{'='*60}")
        print(f"[Pipeline] Contract analysis: {len(clauses)} clauses")
        print(f"{'='*60}")

        results = []
        counts = {"low": 0, "medium": 0, "high": 0}

        for clause in clauses:
            a = self.analyze_clause(clause.get("text", ""), clause.get("number", 0))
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
                "pipeline": "8-Stage Advanced RAG",
                "mode": ("cloud (Groq API)" if Config.USE_CLOUD_LLM
                         else "local (Ollama)"),
                "stages": [
                    "1: Data Processing (index-time)",
                    "2: Embedding + FAISS + BM25",
                    "3: Query Rewrite",
                    "4: Hybrid Retrieval (FAISS + BM25 + RRF)",
                    "5: Cross-Encoder Reranker",
                    "6: Context Filter",
                    f"7: LLM Generator ({Config.get_llm_model()})",
                    "8: Answer Verification",
                ],
            },
        }

    # ── health check (backward-compatible) ──

    def check_health(self) -> Dict:
        """Check all pipeline components."""
        health = {
            "overall": True,
            "mode": "cloud" if Config.USE_CLOUD_LLM else "local",
            "pipeline": "8-stage-rag",
            "models": {},
            "warnings": [],
        }

        # LLM
        if Config.USE_CLOUD_LLM:
            try:
                r = requests.get(
                    "https://api.groq.com/openai/v1/models",
                    headers={"Authorization": f"Bearer {Config.GROQ_API_KEY}"},
                    timeout=5,
                )
                health["models"]["groq_api"] = "healthy" if r.status_code == 200 else f"error ({r.status_code})"
                if r.status_code != 200:
                    health["overall"] = False
                    health["warnings"].append("Groq API không khả dụng")
            except Exception as e:
                health["models"]["groq_api"] = "unavailable"
                health["overall"] = False
                health["warnings"].append(f"Groq API error: {str(e)[:100]}")
        else:
            try:
                r = requests.get(f"{Config.OLLAMA_BASE_URL}/api/tags", timeout=5)
                health["models"]["ollama"] = "healthy" if r.status_code == 200 else "error"
                if r.status_code != 200:
                    health["overall"] = False
                    health["warnings"].append("Ollama không khả dụng")
            except Exception as e:
                health["models"]["ollama"] = "unavailable"
                health["overall"] = False
                health["warnings"].append(f"Ollama error: {str(e)[:100]}")

        # Indexes
        vs = Path(Config.VECTOR_STORE_PATH)
        health["models"]["faiss"] = "ready" if (vs / "index.faiss").exists() else "not_found"
        health["models"]["bm25"] = "ready" if (vs / "bm25_data.pkl").exists() else "not_found"
        
        if not (vs / "index.faiss").exists():
            health["overall"] = False
            health["warnings"].append("VectorStore chưa được tạo - RAG sẽ không có context pháp luật")
        
        if not (vs / "bm25_data.pkl").exists():
            health["warnings"].append("BM25 index missing - keyword search không khả dụng")

        # Metadata
        meta_path = vs / "metadata.json"
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                health["models"]["vectorstore_chunks"] = meta.get("total_chunks", 0)
                health["models"]["vectorstore_created"] = meta.get("created_at", "?")
                health["models"]["vectorstore_sources"] = len(meta.get("sources", []))
            except Exception:
                pass
        else:
            health["models"]["vectorstore_chunks"] = 0
            health["models"]["vectorstore_created"] = None
            health["models"]["vectorstore_sources"] = 0

        return health


# ==================== SINGLETON ====================

_ai_service_instance = None


def get_ai_service() -> LegalAIService:
    """Get singleton instance."""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = LegalAIService()
    return _ai_service_instance


# backward compat
ai_service = None


def init_ai_service():
    global ai_service
    ai_service = get_ai_service()
    return ai_service


# ==================== CLI TEST ====================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🧪 TEST: 8-STAGE RAG PIPELINE")
    print("=" * 60)

    svc = LegalAIService()

    clause = "Thời gian thử việc là 90 ngày với mức lương bằng 80% lương chính thức."
    print(f"\n📝 Test clause: {clause}")

    result = svc.analyze_clause(clause, clause_number=1)
    print("\n📊 Result:")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    print("\n🏥 Health:")
    print(json.dumps(svc.check_health(), ensure_ascii=False, indent=2))
