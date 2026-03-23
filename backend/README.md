# 🔧 LegalAI Backend API

FastAPI backend cho hệ thống LegalAI Contract Analyzer

## 📋 Tech Stack

- **Framework**: FastAPI 0.109.0
- **Database**: PostgreSQL 15+ với SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: Bcrypt
- **CORS**: Enabled cho development

## 🚀 Quick Start

### 1. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 2. Cấu hình environment
File `.env` đã được tạo với cấu hình mặc định:
```
DATABASE_URL=postgresql://legalai_user:AdnosNghia2004@@localhost:5432/legalai_db
SECRET_KEY=legalai-secret-key-change-in-production-2026
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### 3. Setup database
```bash
python setup_database.py
```

Script này sẽ:
- Tạo tất cả tables từ `Database-Design/02_TABLES_DETAIL.sql`
- Tạo indexes từ `Database-Design/03_INDEXES.sql`
- Insert seed data với 2 test accounts (passwords đã hash)

### 4. Chạy server
```bash
# Development mode với auto-reload
uvicorn main:app --reload

# Hoặc
python main.py
```

Server sẽ chạy tại: http://localhost:8000

## 📚 API Documentation

### Swagger UI
http://localhost:8000/docs

### ReDoc
http://localhost:8000/redoc

## 🔐 Authentication

### Login
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "admin@legalai.com",
  "password": "AdnosNghia2004@"
}

Response:
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

### Get Current User
```bash
GET /api/auth/me
Authorization: Bearer <token>

Response:
{
  "id": "uuid",
  "email": "admin@legalai.com",
  "full_name": "Admin LegalAI",
  "role": "admin",
  ...
}
```

## 📊 API Endpoints

### Auth
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Users
- `GET /api/users` - Get all users (Admin only)

### Contracts
- `GET /api/contracts` - Get contracts (filtered by role)
- `GET /api/contracts/{id}` - Get contract by ID
- `GET /api/contracts/{id}/clauses` - Get contract clauses

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/dashboard/recent-contracts` - Get recent contracts

### Legal Rules
- `GET /api/legal-rules` - Get legal rules

### Health
- `GET /health` - Health check

## 🗄️ Database Models

### User
- id (UUID)
- email (unique)
- password_hash
- full_name
- role (admin, legal_counsel, hr_manager, viewer)
- department
- phone
- is_active
- created_at
- last_login

### Contract
- id (UUID)
- user_id (FK)
- file_name
- file_path
- file_size
- file_type
- status (pending, processing, completed, failed)
- uploaded_at
- processed_at
- total_clauses
- risk_high_count
- risk_medium_count
- risk_safe_count
- overall_risk_score

### Clause
- id (UUID)
- contract_id (FK)
- clause_number
- clause_text
- category
- risk_level (safe, medium, high)
- risk_score
- explanation
- legal_references
- created_at

### LegalRule
- id (UUID)
- rule_name
- rule_description
- category
- risk_level
- keywords
- legal_basis
- is_active
- created_at
- updated_at

### LegalDocument
- id (UUID)
- doc_code (unique)
- doc_name
- doc_type
- issued_date
- effective_date
- issuing_body
- summary
- full_text
- created_at

## 🔒 Security

### Password Hashing
- Sử dụng Bcrypt với salt rounds mặc định
- Passwords không bao giờ được lưu plain text

### JWT Tokens
- Expire sau 24 giờ (1440 phút)
- Algorithm: HS256
- Secret key nên thay đổi trong production

### CORS
- Hiện tại allow all origins cho development
- Trong production, chỉ định exact origins

## 🧪 Testing

### Test với curl
```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@legalai.com","password":"AdnosNghia2004@"}'

# Get dashboard stats (với token)
curl http://localhost:8000/api/dashboard/stats \
  -H "Authorization: Bearer <your-token>"
```

### Test Accounts
```
Admin:
  Email: admin@legalai.com
  Password: AdnosNghia2004@
  Role: admin

User:
  Email: user@legalai.com
  Password: AdnosNghia2004@
  Role: viewer
```

## 📁 Project Structure

```
backend/
├── main.py                      # FastAPI app & routes
├── database.py                  # Database connection
├── models.py                    # SQLAlchemy models
├── schemas.py                   # Pydantic schemas
├── auth.py                      # Authentication logic
├── ai_service_v2.py            # 8-Stage RAG Pipeline (NEW)
├── ai_service_parallel.py      # Parallel processing (NEW)
├── contract_processor.py       # Contract analysis
├── document_service.py         # Legal docs management (NEW)
├── vectorstore_service.py      # VectorStore management (NEW)
├── audit_service.py            # Audit logging (NEW)
├── admin_routes.py             # Admin endpoints (NEW)
├── setup_database.py           # Database setup script
├── create_vectorstore.py       # VectorStore creation (NEW)
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── README.md                   # This file
├── RERANKER_QUICKSTART.md      # Reranker guide (NEW)
└── test_reranker_comparison.py # Reranker test (NEW)
```

## 🤖 AI Service (8-Stage RAG Pipeline)

### Overview
LegalAI sử dụng pipeline RAG 8-bước tiên tiến:

**Index-time (offline)**:
1. Data Processing - Tiền xử lý dữ liệu luật
2. Embedding + Index - Tạo FAISS & BM25 indexes

**Query-time (online)**:
3. Query Rewrite - Tối ưu hóa truy vấn
4. Hybrid Retrieval - FAISS + BM25 + RRF fusion
5. **Reranker** - Cross-Encoder reranking (3 options)
6. Context Filter - Lọc và deduplicate
7. LLM Generator - Sinh phân tích
8. Answer Verification - Kiểm chứng tham chiếu

### Reranker Models (Stage 5)

Hệ thống hỗ trợ 3 reranker models:

| Model | Size | Accuracy | Speed | Use Case |
|-------|------|----------|-------|----------|
| **MS MARCO MiniLM** | 120MB | Good | Fast | Testing, dev |
| **ViRanker** | ~2GB | Excellent | Medium | Production VN (RECOMMENDED) |
| **Qwen3-0.6B** | 600MB | Excellent | Fast | Multilingual |

### Configuration

Edit `backend/.env`:

```bash
# Reranker type (ms-marco, viranker, qwen3-0.6b)
RERANKER_TYPE=viranker

# Query rewrite mode (template, llm)
QUERY_REWRITE_MODE=template

# LLM mode (local Ollama or cloud Groq)
USE_CLOUD_LLM=false
OLLAMA_LLM_MODEL=llama3.1:8b
GROQ_API_KEY=your_key_here

# Parallel processing
ENABLE_PARALLEL_PROCESSING=true
PARALLEL_MODE=standard  # sequential, standard, fast
```

### Quick Start

1. **Choose reranker**:
   ```bash
   # For Vietnamese production (recommended)
   RERANKER_TYPE=viranker
   
   # For testing/development
   RERANKER_TYPE=ms-marco
   
   # For multilingual
   RERANKER_TYPE=qwen3-0.6b
   ```

2. **Create VectorStore** (first time only):
   ```bash
   python create_vectorstore.py
   ```

3. **Test reranker performance**:
   ```bash
   python test_reranker_comparison.py
   ```

4. **Start server**:
   ```bash
   python main.py
   ```

### Performance

- **ViRanker**: +15-20% accuracy on Vietnamese text
- **Parallel mode**: 2x speedup (6 min → 3 min per contract)
- **RAM impact**: +500MB - 2GB (depending on reranker)

### Documentation

- **Reranker Guide**: `RERANKER_QUICKSTART.md`
- **RAG Pipeline**: `MO_HINH_RAG_8_BUOC_CHI_TIET.md`
- **Parallel Processing**: `PARALLEL_PROCESSING_COMPLETE.md`
- **Admin Features**: `ADMIN_LEGAL_DOCS_FULL_STACK_COMPLETE.md`

## 🐛 Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt --force-reinstall
```

### "could not connect to server"
- Kiểm tra PostgreSQL đang chạy
- Kiểm tra credentials trong `.env`
- Kiểm tra port 5432

### "relation does not exist"
```bash
python setup_database.py
```

## 📝 Notes

- Database schema được định nghĩa trong `Database-Design/`
- Seed data bao gồm 2 users, sample contracts, legal rules
- CORS được enable cho development, cần cấu hình lại cho production
- JWT secret key nên thay đổi trong production

---

**Version**: 1.0.0
**Created**: 29/01/2026
