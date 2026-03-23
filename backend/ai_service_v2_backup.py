"""
LegalAI Contract Analyzer - AI Service v2
Hệ thống 4 Model Pipeline theo yêu cầu:
- Model 1: Embedding (BKAI Vietnamese Bi-Encoder)
- Model 2: Retriever + Reranker (FAISS + Cross-Encoder)
- Model 3: LLM Core (Llama 3.1 8B - Sinh câu trả lời)
- Model 4: Risk Classifier (Llama 3.2 3B - Phân loại rủi ro)

Hỗ trợ 2 môi trường:
- LOCAL: Ollama (development)
- CLOUD: Groq API (production - FREE tier)
"""

import os
import json
import requests
from typing import Dict, List, Optional, Tuple
from enum import Enum
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==================== CONFIGURATION ====================

class Config:
    """Cấu hình hệ thống - Hỗ trợ Local (Ollama) và Cloud (Groq)"""
    
    # ========== ENVIRONMENT MODE ==========
    # Set USE_CLOUD_LLM=true để dùng Groq API (production)
    # Set USE_CLOUD_LLM=false hoặc không set để dùng Ollama (local)
    USE_CLOUD_LLM = os.getenv("USE_CLOUD_LLM", "false").lower() == "true"
    
    # ========== LOCAL: OLLAMA CONFIG ==========
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "legalai-llama-v5:latest")
    OLLAMA_CLASSIFIER_MODEL = os.getenv("OLLAMA_CLASSIFIER_MODEL", "llama3.1:8b")
    
    # ========== CLOUD: GROQ API CONFIG (FREE) ==========
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    GROQ_LLM_MODEL = os.getenv("GROQ_LLM_MODEL", "llama-3.1-8b-instant")
    GROQ_CLASSIFIER_MODEL = os.getenv("GROQ_CLASSIFIER_MODEL", "llama-3.2-3b-preview")
    
    # ========== ACTIVE MODELS (auto-select based on environment) ==========
    @classmethod
    def get_llm_model(cls):
        return cls.GROQ_LLM_MODEL if cls.USE_CLOUD_LLM else cls.OLLAMA_LLM_MODEL
    
    @classmethod
    def get_classifier_model(cls):
        return cls.GROQ_CLASSIFIER_MODEL if cls.USE_CLOUD_LLM else cls.OLLAMA_CLASSIFIER_MODEL
    
    # ========== EMBEDDING & RERANKER (always local) ==========
    EMBEDDING_MODEL = "bkai-foundation-models/vietnamese-bi-encoder"
    RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-12-v2"
    TOP_K_RETRIEVE = 10  # Retrieve nhiều hơn
    TOP_K_RERANK = 3     # Sau rerank giữ lại top-3
    
    # ========== VECTOR STORE ==========
    VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "../Data/luat_vectorstore")
    LEGAL_DOCS_PATH = "../Data/legal_docs_txt/luat_phap_ly_2026"
    
    # Chunk settings
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 100
    
    @classmethod
    def print_config(cls):
        """In ra cấu hình hiện tại"""
        mode = "☁️ CLOUD (Groq API)" if cls.USE_CLOUD_LLM else "🖥️ LOCAL (Ollama)"
        print(f"\n{'='*60}")
        print(f"⚙️ CONFIGURATION - Mode: {mode}")
        print(f"{'='*60}")
        print(f"LLM Model: {cls.get_llm_model()}")
        print(f"Classifier Model: {cls.get_classifier_model()}")
        print(f"Embedding Model: {cls.EMBEDDING_MODEL}")
        print(f"Reranker Model: {cls.RERANKER_MODEL}")
        if cls.USE_CLOUD_LLM:
            print(f"Groq API Key: {'***' + cls.GROQ_API_KEY[-4:] if cls.GROQ_API_KEY else 'NOT SET!'}")
        print(f"{'='*60}\n")


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# ==================== MODEL 1: EMBEDDING ====================

class EmbeddingModel:
    """
    Model 1: Vietnamese Bi-Encoder
    Nhiệm vụ: Biến văn bản luật/hợp đồng thành vector để tìm kiếm ngữ nghĩa
    """
    
    def __init__(self):
        self.model_name = Config.EMBEDDING_MODEL
        self._model = None
        print(f"[Model 1] Embedding Model initialized: {self.model_name}")
    
    def _load_model(self):
        """Lazy load model"""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
                print(f"[Model 1] ✅ Loaded embedding model: {self.model_name}")
            except Exception as e:
                print(f"[Model 1] ❌ Failed to load embedding model: {e}")
                raise
        return self._model
    
    def encode(self, texts: List[str]) -> List[List[float]]:
        """Encode texts thành vectors"""
        model = self._load_model()
        embeddings = model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()
    
    def encode_single(self, text: str) -> List[float]:
        """Encode single text"""
        return self.encode([text])[0]


# ==================== MODEL 2: RETRIEVER + RERANKER ====================

class RetrieverReranker:
    """
    Model 2: FAISS Retriever + Cross-Encoder Reranker
    Nhiệm vụ: 
    - Retrieve: Tìm top-K đoạn luật liên quan (dựa trên embedding similarity)
    - Rerank: Xếp hạng lại để chọn top-N chính xác nhất (dựa trên cross-encoder)
    """
    
    def __init__(self, embedding_model: EmbeddingModel):
        self.embedding_model = embedding_model
        self.reranker_model_name = Config.RERANKER_MODEL
        self._reranker = None
        self._vectorstore = None
        print(f"[Model 2] Retriever + Reranker initialized")
        print(f"[Model 2] Reranker model: {self.reranker_model_name}")
    
    def _load_reranker(self):
        """Lazy load Cross-Encoder reranker"""
        if self._reranker is None:
            try:
                from sentence_transformers import CrossEncoder
                self._reranker = CrossEncoder(self.reranker_model_name)
                print(f"[Model 2] ✅ Loaded reranker model: {self.reranker_model_name}")
            except Exception as e:
                print(f"[Model 2] ⚠️ Failed to load reranker, will skip reranking: {e}")
                self._reranker = "FAILED"
        return self._reranker if self._reranker != "FAILED" else None
    
    def _load_vectorstore(self):
        """Load FAISS vectorstore"""
        if self._vectorstore is None:
            try:
                from langchain_community.vectorstores import FAISS
                from langchain_community.embeddings import HuggingFaceEmbeddings
                
                embeddings = HuggingFaceEmbeddings(
                    model_name=Config.EMBEDDING_MODEL,
                    model_kwargs={'device': 'cpu'},
                    encode_kwargs={'normalize_embeddings': True}
                )
                
                if os.path.exists(Config.VECTOR_STORE_PATH):
                    self._vectorstore = FAISS.load_local(
                        Config.VECTOR_STORE_PATH,
                        embeddings,
                        allow_dangerous_deserialization=True
                    )
                    print(f"[Model 2] ✅ Loaded vectorstore from {Config.VECTOR_STORE_PATH}")
                else:
                    print(f"[Model 2] ⚠️ Vectorstore not found, will create on first use")
                    self._vectorstore = "NOT_FOUND"
            except Exception as e:
                print(f"[Model 2] ❌ Failed to load vectorstore: {e}")
                self._vectorstore = "FAILED"
        
        return self._vectorstore if self._vectorstore not in ["NOT_FOUND", "FAILED"] else None
    
    def retrieve(self, query: str, top_k: int = None) -> List[Dict]:
        """
        Retrieve top-K documents từ vectorstore
        
        Args:
            query: Câu truy vấn
            top_k: Số lượng documents cần retrieve
            
        Returns:
            List[Dict] với keys: content, metadata, score
        """
        top_k = top_k or Config.TOP_K_RETRIEVE
        vectorstore = self._load_vectorstore()
        
        if vectorstore is None:
            print(f"[Model 2] ⚠️ Vectorstore not available, returning empty")
            return []
        
        try:
            # Similarity search với score
            results = vectorstore.similarity_search_with_score(query, k=top_k)
            
            documents = []
            for doc, score in results:
                documents.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "similarity_score": float(score)
                })
            
            print(f"[Model 2] Retrieved {len(documents)} documents")
            return documents
            
        except Exception as e:
            print(f"[Model 2] ❌ Retrieve error: {e}")
            return []
    
    def rerank(self, query: str, documents: List[Dict], top_k: int = None) -> List[Dict]:
        """
        Rerank documents sử dụng Cross-Encoder
        
        Args:
            query: Câu truy vấn
            documents: List documents từ retrieve
            top_k: Số lượng documents giữ lại sau rerank
            
        Returns:
            List[Dict] đã được rerank, thêm rerank_score
        """
        top_k = top_k or Config.TOP_K_RERANK
        reranker = self._load_reranker()
        
        if reranker is None or len(documents) == 0:
            print(f"[Model 2] ⚠️ Reranker not available, returning top-{top_k} by similarity")
            return documents[:top_k]
        
        try:
            # Tạo pairs (query, document) cho cross-encoder
            pairs = [[query, doc["content"]] for doc in documents]
            
            # Predict relevance scores
            scores = reranker.predict(pairs)
            
            # Gắn score vào documents
            for doc, score in zip(documents, scores):
                doc["rerank_score"] = float(score)
            
            # Sort by rerank_score (cao hơn = liên quan hơn)
            reranked = sorted(documents, key=lambda x: x["rerank_score"], reverse=True)
            
            print(f"[Model 2] ✅ Reranked {len(documents)} → top-{top_k}")
            return reranked[:top_k]
            
        except Exception as e:
            print(f"[Model 2] ⚠️ Rerank error: {e}, returning by similarity")
            return documents[:top_k]
    
    def retrieve_and_rerank(self, query: str) -> List[Dict]:
        """
        Full pipeline: Retrieve top-K → Rerank → top-N
        
        Args:
            query: Điều khoản hợp đồng cần phân tích
            
        Returns:
            List[Dict] top-N documents sau khi rerank
        """
        # Step 1: Retrieve nhiều (top-10)
        documents = self.retrieve(query, top_k=Config.TOP_K_RETRIEVE)
        
        if len(documents) == 0:
            return []
        
        # Step 2: Rerank xuống top-3
        reranked = self.rerank(query, documents, top_k=Config.TOP_K_RERANK)
        
        return reranked


# ==================== MODEL 3: LLM CORE ====================

class LLMCore:
    """
    Model 3: Llama 3.1 8B - LLM Core
    Nhiệm vụ: Tổng hợp RAG + trả lời tự nhiên, giải thích pháp lý
    Hỗ trợ: Ollama (local) + Groq API (cloud)
    """
    
    def __init__(self):
        self.use_cloud = Config.USE_CLOUD_LLM
        self.model = Config.get_llm_model()
        
        if self.use_cloud:
            self.api_url = Config.GROQ_API_URL
            self.api_key = Config.GROQ_API_KEY
            print(f"[Model 3] LLM Core initialized (CLOUD/Groq): {self.model}")
        else:
            self.base_url = Config.OLLAMA_BASE_URL
            print(f"[Model 3] LLM Core initialized (LOCAL/Ollama): {self.model}")
    
    def _call_ollama(self, prompt: str, temperature: float = 0.1) -> str:
        """Call Ollama API (local)"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": temperature}
                },
                timeout=120
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                print(f"[Model 3] ❌ Ollama error: {response.status_code}")
                return ""
        except Exception as e:
            print(f"[Model 3] ❌ Ollama error: {e}")
            return ""
    
    def _call_groq(self, prompt: str, temperature: float = 0.1) -> str:
        """Call Groq API (cloud - FREE)"""
        try:
            response = requests.post(
                self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "Bạn là chuyên gia pháp lý Việt Nam, chuyên phân tích hợp đồng lao động."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": temperature,
                    "max_tokens": 2000
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                print(f"[Model 3] ❌ Groq error: {response.status_code} - {response.text}")
                return ""
        except Exception as e:
            print(f"[Model 3] ❌ Groq error: {e}")
            return ""
    
    def generate(self, prompt: str, temperature: float = 0.1) -> str:
        """
        Generate response từ LLM (auto-select local/cloud)
        
        Args:
            prompt: Prompt đầy đủ với context
            temperature: Độ sáng tạo (0.0-1.0)
            
        Returns:
            str: Response từ LLM
        """
        if self.use_cloud:
            return self._call_groq(prompt, temperature)
        else:
            return self._call_ollama(prompt, temperature)
    
    def analyze_with_context(self, clause: str, legal_context: List[Dict]) -> Dict:
        """
        Phân tích điều khoản với context pháp luật (RAG)
        
        Args:
            clause: Điều khoản hợp đồng
            legal_context: List documents từ retriever
            
        Returns:
            Dict với explanation, legal_references, recommendations
        """
        # Tạo context từ documents
        context_text = "\n\n---\n\n".join([
            f"[Nguồn: {doc.get('metadata', {}).get('source', 'Unknown')}]\n{doc['content']}"
            for doc in legal_context
        ])
        
        prompt = f"""Bạn là chuyên gia pháp lý Việt Nam. Phân tích điều khoản hợp đồng dựa trên văn bản pháp luật được cung cấp.

ĐIỀU KHOẢN CẦN PHÂN TÍCH:
{clause}

VĂN BẢN PHÁP LUẬT LIÊN QUAN:
{context_text if context_text else "Không tìm thấy văn bản liên quan"}

YÊU CẦU:
1. Giải thích tính hợp pháp của điều khoản
2. Trích dẫn chính xác điều luật liên quan (nếu có)
3. Đưa ra khuyến nghị cải thiện (nếu cần)

TRẢ LỜI BẰNG JSON FORMAT:
{{
    "explanation": "Giải thích chi tiết 3-5 câu về tính hợp pháp",
    "legal_references": ["Điều X Bộ luật Lao động 2019", "Điều Y Luật BVDLCN 91/2025"],
    "recommendations": "Khuyến nghị cải thiện nếu có rủi ro, hoặc 'Điều khoản hợp lệ, không cần sửa đổi'"
}}

JSON:"""

        response = self.generate(prompt)
        
        # Parse JSON response
        try:
            # Tìm JSON trong response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                result = json.loads(json_str)
                return {
                    "explanation": result.get("explanation", ""),
                    "legal_references": result.get("legal_references", []),
                    "recommendations": result.get("recommendations", "")
                }
        except json.JSONDecodeError:
            pass
        
        # Fallback nếu không parse được
        return {
            "explanation": response[:500] if response else "Không thể phân tích",
            "legal_references": [],
            "recommendations": "Cần xem xét thêm"
        }


# ==================== MODEL 4: RISK CLASSIFIER ====================

class RiskClassifier:
    """
    Model 4: Llama 3.2 3B - Risk Classifier
    Nhiệm vụ: Phân loại rủi ro (Low/Medium/High) - TÁCH RIÊNG khỏi LLM Core
    Sử dụng zero-shot/few-shot classification với model nhỏ
    Hỗ trợ: Ollama (local) + Groq API (cloud)
    """
    
    def __init__(self):
        self.use_cloud = Config.USE_CLOUD_LLM
        self.model = Config.get_classifier_model()
        
        if self.use_cloud:
            self.api_url = Config.GROQ_API_URL
            self.api_key = Config.GROQ_API_KEY
            print(f"[Model 4] Risk Classifier initialized (CLOUD/Groq): {self.model}")
        else:
            self.base_url = Config.OLLAMA_BASE_URL
            print(f"[Model 4] Risk Classifier initialized (LOCAL/Ollama): {self.model}")
    
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama với model classifier (local)"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {"temperature": 0.0}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            return ""
        except Exception as e:
            print(f"[Model 4] ❌ Ollama error: {e}")
            return ""
    
    def _call_groq(self, prompt: str) -> str:
        """Call Groq API cho classification (cloud - FREE)"""
        try:
            response = requests.post(
                self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "Bạn là hệ thống phân loại rủi ro pháp lý. Luôn trả lời bằng JSON format."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.0,
                    "max_tokens": 500,
                    "response_format": {"type": "json_object"}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                print(f"[Model 4] ❌ Groq error: {response.status_code}")
                return ""
        except Exception as e:
            print(f"[Model 4] ❌ Groq error: {e}")
            return ""
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM (auto-select local/cloud)"""
        if self.use_cloud:
            return self._call_groq(prompt)
        else:
            return self._call_ollama(prompt)
    
    def classify(self, clause: str) -> Dict:
        """
        Zero-shot classification - Phân loại rủi ro điều khoản
        
        Args:
            clause: Điều khoản cần phân loại
            
        Returns:
            Dict với risk_level, risk_score, category
        """
        prompt = f"""Bạn là hệ thống phân loại rủi ro pháp lý. Phân loại điều khoản hợp đồng lao động sau.

ĐIỀU KHOẢN:
{clause}

TIÊU CHÍ PHÂN LOẠI:
- HIGH (Rủi ro cao): Vi phạm pháp luật, bất lợi nghiêm trọng cho người lao động
- MEDIUM (Rủi ro trung bình): Cần xem xét, có thể gây bất lợi
- LOW (Rủi ro thấp): Hợp pháp, công bằng cho các bên

DANH MỤC:
- salary: Lương, thưởng, phụ cấp
- working_hours: Giờ làm việc, nghỉ phép
- termination: Chấm dứt hợp đồng, sa thải
- probation: Thử việc
- data_protection: Bảo vệ dữ liệu cá nhân (PDPD)
- benefits: Phúc lợi, bảo hiểm
- other: Khác

TRẢ LỜI ĐÚNG JSON FORMAT (KHÔNG THÊM TEXT):
{{
    "risk_level": "low|medium|high",
    "risk_score": 0.0-1.0,
    "category": "salary|working_hours|termination|probation|data_protection|benefits|other",
    "brief_reason": "Lý do ngắn gọn 1 câu"
}}

JSON:"""

        response = self._call_llm(prompt)
        
        # Parse response
        try:
            if response:
                start_idx = response.find('{')
                end_idx = response.rfind('}') + 1
                
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                    result = json.loads(json_str)
                    
                    return {
                        "risk_level": result.get("risk_level", "medium"),
                        "risk_score": float(result.get("risk_score", 0.5)),
                        "category": result.get("category", "other"),
                        "brief_reason": result.get("brief_reason", "")
                    }
        except (json.JSONDecodeError, ValueError) as e:
            print(f"[Model 4] ⚠️ Parse error: {e}")
        
        # Fallback: Rule-based classification
        return self._fallback_classify(clause)
    
    def _fallback_classify(self, clause: str) -> Dict:
        """
        Simple fallback khi LLM không phản hồi
        Trả về mức rủi ro trung bình để đảm bảo safety
        """
        return {
            "risk_level": "medium",
            "risk_score": 0.5,
            "category": "other",
            "brief_reason": "Cần xem xét - LLM không phản hồi"
        }


# ==================== MAIN PIPELINE ====================

class LegalAIService:
    """
    Main Service - Tích hợp 4 Model Pipeline
    
    Pipeline:
    1. Model 4 (Classifier): Phân loại rủi ro trước
    2. Model 1 (Embedding): Encode query
    3. Model 2 (Retriever + Reranker): Tìm văn bản pháp luật liên quan
    4. Model 3 (LLM Core): Sinh giải thích chi tiết với RAG context
    """
    
    def __init__(self):
        print("\n" + "="*60)
        print("🚀 KHỞI TẠO LEGALAI SERVICE - 4 MODEL PIPELINE")
        print("="*60)
        
        # Print config
        Config.print_config()
        
        # Initialize models
        self.embedding_model = EmbeddingModel()
        self.retriever_reranker = RetrieverReranker(self.embedding_model)
        self.llm_core = LLMCore()
        self.risk_classifier = RiskClassifier()
        
        print("\n" + "="*60)
        print("✅ LEGALAI SERVICE READY")
        print("="*60 + "\n")
    
    def analyze_clause(self, clause_text: str, clause_number: int = 0) -> Dict:
        """
        Phân tích một điều khoản - Full Pipeline
        
        Args:
            clause_text: Nội dung điều khoản
            clause_number: Số thứ tự điều khoản
            
        Returns:
            Dict với đầy đủ thông tin phân tích
        """
        print(f"\n[Pipeline] Analyzing clause {clause_number}...")
        
        # Step 1: Model 4 - Phân loại rủi ro trước (nhanh, model nhỏ)
        print("[Pipeline] Step 1: Risk Classification (Model 4)")
        classification = self.risk_classifier.classify(clause_text)
        
        # Step 2: Model 2 - Retrieve + Rerank văn bản pháp luật
        print("[Pipeline] Step 2: Retrieve + Rerank (Model 2)")
        legal_context = self.retriever_reranker.retrieve_and_rerank(clause_text)
        
        # Step 3: Model 3 - Sinh giải thích chi tiết với RAG
        print("[Pipeline] Step 3: Generate Explanation (Model 3)")
        analysis = self.llm_core.analyze_with_context(clause_text, legal_context)
        
        # Combine results
        result = {
            "clause_number": clause_number,
            "clause_text": clause_text,
            # Từ Model 4 (Classifier)
            "risk_level": classification["risk_level"],
            "risk_score": classification["risk_score"],
            "category": classification["category"],
            # Từ Model 3 (LLM Core + RAG)
            "explanation": analysis["explanation"],
            "legal_references": analysis["legal_references"],
            "recommendations": analysis["recommendations"],
            # Metadata
            "retrieved_docs_count": len(legal_context),
            "model_info": {
                "mode": "cloud" if Config.USE_CLOUD_LLM else "local",
                "classifier": Config.get_classifier_model(),
                "llm_core": Config.get_llm_model(),
                "embedding": Config.EMBEDDING_MODEL,
                "reranker": Config.RERANKER_MODEL
            }
        }
        
        print(f"[Pipeline] ✅ Analysis complete: risk_level={classification['risk_level']}")
        return result
    
    def analyze_contract(self, clauses: List[Dict]) -> Dict:
        """
        Phân tích toàn bộ hợp đồng
        
        Args:
            clauses: List các điều khoản với 'number', 'title', 'text'
            
        Returns:
            Dict với tổng hợp và chi tiết từng điều khoản
        """
        print(f"\n[Pipeline] Analyzing contract with {len(clauses)} clauses...")
        
        results = []
        risk_counts = {"low": 0, "medium": 0, "high": 0}
        
        for clause in clauses:
            analysis = self.analyze_clause(
                clause.get("text", ""),
                clause.get("number", 0)
            )
            analysis["clause_title"] = clause.get("title", "")
            results.append(analysis)
            risk_counts[analysis["risk_level"]] += 1
        
        total_clauses = len(clauses)
        overall_risk_score = sum(r["risk_score"] for r in results) / total_clauses if total_clauses > 0 else 0
        
        return {
            "total_clauses": total_clauses,
            "risk_high_count": risk_counts["high"],
            "risk_medium_count": risk_counts["medium"],
            "risk_low_count": risk_counts["low"],
            "overall_risk_score": overall_risk_score,
            "clause_analyses": results,
            "pipeline_info": {
                "mode": "cloud (Groq API)" if Config.USE_CLOUD_LLM else "local (Ollama)",
                "model_1": "BKAI Vietnamese Bi-Encoder",
                "model_2": "FAISS + Cross-Encoder Reranker",
                "model_3": f"{Config.get_llm_model()} (LLM Core)",
                "model_4": f"{Config.get_classifier_model()} (Risk Classifier)"
            }
        }
    
    def check_health(self) -> Dict:
        """Check health của tất cả models và services"""
        health = {
            "overall": True,
            "mode": "cloud" if Config.USE_CLOUD_LLM else "local",
            "models": {}
        }
        
        if Config.USE_CLOUD_LLM:
            # Check Groq API
            try:
                response = requests.get(
                    "https://api.groq.com/openai/v1/models",
                    headers={"Authorization": f"Bearer {Config.GROQ_API_KEY}"},
                    timeout=5
                )
                if response.status_code == 200:
                    health["models"]["groq_api"] = "healthy"
                    health["models"]["llm_core"] = f"available ({Config.get_llm_model()})"
                    health["models"]["classifier"] = f"available ({Config.get_classifier_model()})"
                else:
                    health["models"]["groq_api"] = f"error ({response.status_code})"
                    health["overall"] = False
            except Exception as e:
                health["models"]["groq_api"] = f"unavailable ({str(e)[:50]})"
                health["overall"] = False
        else:
            # Check Ollama (local)
            try:
                response = requests.get(f"{Config.OLLAMA_BASE_URL}/api/tags", timeout=5)
                if response.status_code == 200:
                    models = response.json().get("models", [])
                    model_names = [m.get("name") for m in models]
                    
                    health["models"]["ollama"] = "healthy"
                    llm_model = Config.get_llm_model()
                    classifier_model = Config.get_classifier_model()
                    health["models"]["llm_core"] = "available" if llm_model in model_names else f"not_found ({llm_model})"
                    health["models"]["classifier"] = "available" if classifier_model in model_names else f"not_found ({classifier_model})"
                else:
                    health["models"]["ollama"] = "error"
                    health["overall"] = False
            except:
                health["models"]["ollama"] = "unavailable"
                health["overall"] = False
        
        # Check vectorstore (always local)
        if os.path.exists(Config.VECTOR_STORE_PATH):
            health["models"]["vectorstore"] = "available"
        else:
            health["models"]["vectorstore"] = "not_found"
        
        return health


# ==================== SINGLETON ====================

# Lazy initialization
_ai_service_instance = None

def get_ai_service() -> LegalAIService:
    """Get singleton instance của LegalAIService"""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = LegalAIService()
    return _ai_service_instance


# For backward compatibility
ai_service = None

def init_ai_service():
    """Initialize AI service (call này khi start server)"""
    global ai_service
    ai_service = get_ai_service()
    return ai_service


# ==================== TEST ====================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 TEST LEGALAI SERVICE - 4 MODEL PIPELINE")
    print("="*60)
    
    # Initialize
    service = LegalAIService()
    
    # Test clause
    test_clause = "Thời gian thử việc là 90 ngày với mức lương bằng 80% lương chính thức."
    
    print(f"\n📝 Test clause: {test_clause}")
    
    # Analyze
    result = service.analyze_clause(test_clause, clause_number=1)
    
    # Print result
    print("\n" + "="*60)
    print("📊 KẾT QUẢ PHÂN TÍCH")
    print("="*60)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # Health check
    print("\n" + "="*60)
    print("🏥 HEALTH CHECK")
    print("="*60)
    health = service.check_health()
    print(json.dumps(health, ensure_ascii=False, indent=2))
