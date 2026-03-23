#!/usr/bin/env python3
"""
LegalAI Contract Analyzer - RAG System
Phân tích điều khoản hợp đồng dựa trên văn bản pháp luật Việt Nam
"""

import os
import json
from pathlib import Path
from typing import List, Dict
import warnings
warnings.filterwarnings('ignore')

# Import LangChain components
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

# ==================== CẤU HÌNH ====================
LEGAL_DOCS_FOLDER = "legal_docs_txt/luat_phap_ly_2026"
VECTOR_STORE_PATH = "luat_vectorstore"
EMBEDDING_MODEL = "bkai-foundation-models/vietnamese-bi-encoder"
OLLAMA_MODEL = "legalai-llama"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
TOP_K_RETRIEVAL = 3

# ==================== HÀM TIỆN ÍCH ====================

def load_legal_documents(folder_path: str) -> List:
    """Load tất cả file .txt từ folder văn bản pháp luật"""
    try:
        print(f"\n📂 Đang load văn bản pháp luật từ: {folder_path}")
        
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"Folder không tồn tại: {folder_path}")
        
        # Load tất cả file .txt
        loader = DirectoryLoader(
            folder_path,
            glob="**/*.txt",
            loader_cls=TextLoader,
            loader_kwargs={'encoding': 'utf-8'}
        )
        documents = loader.load()
        
        print(f"✅ Đã load {len(documents)} file văn bản pháp luật")
        return documents
        
    except Exception as e:
        print(f"❌ Lỗi khi load documents: {e}")
        return []

def split_documents(documents: List, chunk_size: int, chunk_overlap: int) -> List:
    """Chia nhỏ văn bản thành chunks"""
    try:
        print(f"\n✂️  Đang chia văn bản thành chunks (size={chunk_size}, overlap={chunk_overlap})...")
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        chunks = text_splitter.split_documents(documents)
        print(f"✅ Đã tạo {len(chunks)} chunks")
        return chunks
        
    except Exception as e:
        print(f"❌ Lỗi khi split documents: {e}")
        return []

def create_or_load_vectorstore(chunks: List, embeddings) -> FAISS:
    """Tạo mới hoặc load vector store FAISS"""
    try:
        # Kiểm tra xem vector store đã tồn tại chưa
        if os.path.exists(VECTOR_STORE_PATH):
            print(f"\n📦 Vector store đã tồn tại, đang load từ: {VECTOR_STORE_PATH}")
            vectorstore = FAISS.load_local(
                VECTOR_STORE_PATH, 
                embeddings,
                allow_dangerous_deserialization=True
            )
            print(f"✅ Đã load vector store thành công")
        else:
            print(f"\n🔨 Đang tạo vector store mới...")
            vectorstore = FAISS.from_documents(chunks, embeddings)
            
            # Lưu vector store
            os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
            vectorstore.save_local(VECTOR_STORE_PATH)
            print(f"✅ Đã lưu vector store tại: {VECTOR_STORE_PATH}")
        
        return vectorstore
        
    except Exception as e:
        print(f"❌ Lỗi khi tạo/load vector store: {e}")
        raise

def initialize_rag_system():
    """Khởi tạo toàn bộ hệ thống RAG"""
    try:
        print("\n" + "="*60)
        print("🚀 KHỞI TẠO HỆ THỐNG RAG LEGALAI")
        print("="*60)
        
        # 1. Load documents
        documents = load_legal_documents(LEGAL_DOCS_FOLDER)
        if not documents:
            raise ValueError("Không có documents nào được load")
        
        # 2. Split thành chunks
        chunks = split_documents(documents, CHUNK_SIZE, CHUNK_OVERLAP)
        if not chunks:
            raise ValueError("Không tạo được chunks")
        
        # 3. Tạo embeddings
        print(f"\n🤖 Đang load embedding model: {EMBEDDING_MODEL}")
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print(f"✅ Đã load embedding model")
        
        # 4. Tạo/Load vector store
        vectorstore = create_or_load_vectorstore(chunks, embeddings)
        
        # 5. Kết nối Ollama
        print(f"\n🦙 Đang kết nối với Ollama model: {OLLAMA_MODEL}")
        try:
            llm = Ollama(
                model=OLLAMA_MODEL,
                temperature=0.1,
                base_url="http://localhost:11434"
            )
            # Test connection
            llm.invoke("test")
            print(f"✅ Đã kết nối Ollama thành công")
        except Exception as e:
            print(f"❌ Không thể kết nối Ollama: {e}")
            print(f"💡 Hãy đảm bảo Ollama đang chạy: ollama serve")
            raise
        
        print("\n" + "="*60)
        print("✅ KHỞI TẠO HỆ THỐNG THÀNH CÔNG")
        print("="*60)
        
        return vectorstore, llm
        
    except Exception as e:
        print(f"\n❌ Lỗi khởi tạo hệ thống: {e}")
        raise

# ==================== HÀM PHÂN TÍCH CHÍNH ====================

def analyze_with_rag(clause: str, vectorstore: FAISS, llm) -> Dict:
    """
    Phân tích điều khoản hợp đồng sử dụng RAG
    
    Args:
        clause: Điều khoản cần phân tích
        vectorstore: FAISS vector store
        llm: Ollama LLM
    
    Returns:
        Dict chứa kết quả phân tích theo format JSON
    """
    try:
        print(f"\n🔍 Đang phân tích điều khoản: '{clause}'")
        
        # 1. Retrieve top-k chunks liên quan
        print(f"📚 Đang tìm kiếm {TOP_K_RETRIEVAL} đoạn luật liên quan...")
        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": TOP_K_RETRIEVAL}
        )
        relevant_docs = retriever.get_relevant_documents(clause)
        
        # Tạo context từ các chunks
        context = "\n\n---\n\n".join([doc.page_content for doc in relevant_docs])
        print(f"✅ Đã tìm thấy {len(relevant_docs)} đoạn luật liên quan")
        
        # 2. Tạo prompt
        prompt_template = """Bạn là chuyên gia pháp lý Việt Nam. Phân tích điều khoản hợp đồng dựa trên văn bản pháp luật.

ĐIỀU KHOẢN CẦN PHÂN TÍCH:
{clause}

VĂN BẢN PHÁP LUẬT LIÊN QUAN:
{context}

YÊU CẦU:
- Đánh giá tính hợp pháp của điều khoản
- Trích dẫn chính xác điều luật liên quan
- Giải thích ngắn gọn, dễ hiểu
- Đưa ra đề xuất nếu có rủi ro

TRẢ LỜI ĐÚNG FORMAT JSON SAU (KHÔNG THÊM TEXT NÀO KHÁC):
{{
    "risk": "✅ Hợp lệ" hoặc "⚠ Có rủi ro" hoặc "❌ Vi phạm",
    "legal_basis": "Điều X Luật Y (năm)",
    "explanation": "Giải thích chi tiết 2-4 câu",
    "suggestion": "Đề xuất sửa nếu có rủi ro, hoặc 'Không cần sửa'"
}}

JSON:"""

        prompt = prompt_template.format(clause=clause, context=context)
        
        # 3. Gọi LLM
        print(f"🤖 Đang gọi Ollama để phân tích...")
        response = llm.invoke(prompt)
        
        # 4. Parse JSON response
        try:
            # Tìm JSON trong response
            response_text = response.strip()
            
            # Xử lý trường hợp có text thừa trước/sau JSON
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                result = json.loads(json_str)
            else:
                # Fallback nếu không parse được
                result = {
                    "risk": "⚠ Có rủi ro",
                    "legal_basis": "Không xác định được",
                    "explanation": response_text[:200],
                    "suggestion": "Cần xem xét thêm"
                }
            
            print(f"✅ Phân tích hoàn tất")
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠ Không parse được JSON, trả về response gốc")
            return {
                "risk": "⚠ Có rủi ro",
                "legal_basis": "Lỗi parse JSON",
                "explanation": response[:200],
                "suggestion": "Cần kiểm tra lại"
            }
        
    except Exception as e:
        print(f"❌ Lỗi khi phân tích: {e}")
        return {
            "risk": "❌ Lỗi",
            "legal_basis": "N/A",
            "explanation": f"Lỗi hệ thống: {str(e)}",
            "suggestion": "Vui lòng thử lại"
        }

# ==================== MAIN ====================

def main():
    """Hàm main - test hệ thống"""
    try:
        # Khởi tạo hệ thống
        vectorstore, llm = initialize_rag_system()
        
        # Test với clause mẫu
        print("\n" + "="*60)
        print("🧪 TEST HỆ THỐNG VỚI CLAUSE MẪU")
        print("="*60)
        
        test_clause = "Thời gian thử việc là 90 ngày."
        result = analyze_with_rag(test_clause, vectorstore, llm)
        
        # In kết quả
        print("\n" + "="*60)
        print("📊 KẾT QUẢ PHÂN TÍCH")
        print("="*60)
        print(f"\n📝 Điều khoản: {test_clause}")
        print(f"\n{json.dumps(result, ensure_ascii=False, indent=2)}")
        print("\n" + "="*60)
        
        return vectorstore, llm
        
    except Exception as e:
        print(f"\n❌ Lỗi trong quá trình chạy: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    vectorstore, llm = main()
    
    # Giữ các biến để có thể test thêm
    if vectorstore and llm:
        print("\n💡 Hệ thống đã sẵn sàng!")
        print("💡 Sử dụng: analyze_with_rag('điều khoản của bạn', vectorstore, llm)")
