# LegalAI - Contract Analysis System

AI-powered contract analysis system for Vietnamese labor contracts.

## 🎯 Features

- ✅ AI Analysis with GPT-4 + RAG
- ✅ Risk Detection (High/Medium/Low)
- ✅ Rule Engine (50+ rules)
- ✅ Admin Dashboard
- ✅ Export Reports (PDF/Excel)
- ✅ Dark Mode
- ✅ Real-time Progress Tracking

## 🏗️ Tech Stack

### Backend
- FastAPI - Python web framework
- PostgreSQL - Database
- Groq API - LLM (Llama 3.1 70B)
- ChromaDB - Vector database
- Sentence Transformers - Embeddings

### Frontend
- Flutter Web - Cross-platform UI
- Provider - State management
- fl_chart - Charts & visualization

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL 12+
- Flutter 3.0+
- Groq API Key

### 1. Setup Database

```sql
psql -U postgres
CREATE DATABASE legalai_db;
```

Run migrations from [legalai-docs/Database-Design](https://github.com/yourname/legalai-docs/tree/main/Database-Design):

```bash
psql -U postgres -d legalai_db -f 01_CREATE_DATABASE.sql
psql -U postgres -d legalai_db -f 02_TABLES_DETAIL.sql
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env
# Update DATABASE_URL and GROQ_API_KEY

# Run backend
python main.py
```

Backend runs at: http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
flutter pub get

# Run web app
flutter run -d chrome --web-port 5000
```

Frontend runs at: http://localhost:5000

### 4. Or use automated script

```powershell
# Windows
.\start_all_services.ps1
```

## 📚 Documentation

Full documentation: [legalai-docs](https://github.com/yourname/legalai-docs)

- [Database Design](https://github.com/yourname/legalai-docs/tree/main/Database-Design)
- [Project Plans](https://github.com/yourname/legalai-docs/tree/main/Plan)
- [Technical Reports](https://github.com/yourname/legalai-docs/tree/main/Baocao)

## 🔧 Configuration

### Backend (.env)

```env
DATABASE_URL=postgresql://user:password@localhost:5432/legalai_db
GROQ_API_KEY=your_groq_api_key
SECRET_KEY=your_secret_key
```

### Frontend (lib/core/config/api_config.dart)

```dart
static const String baseUrl = 'http://localhost:8000';
```

## 📊 API Endpoints

- `GET /api/ai/health` - Health check
- `POST /api/contracts/upload` - Upload contract
- `GET /api/contracts/{id}` - Get contract analysis
- `GET /api/admin/dashboard` - Admin statistics
- Full API docs: http://localhost:8000/docs

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
flutter test
```

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check .env file
cat backend/.env

# Check database connection
python backend/test_connection.py
```

### Frontend won't build
```bash
# Clean cache
flutter clean
flutter pub get

# Rebuild
flutter run -d chrome
```

## 📝 Project Structure

```
legalai-app/
├── backend/              # FastAPI backend
│   ├── main.py          # Entry point
│   ├── ai_service_v3.py # AI analysis
│   ├── rules/           # Rule engine
│   └── requirements.txt
│
├── frontend/            # Flutter web
│   ├── lib/
│   │   ├── screens/    # UI screens
│   │   ├── widgets/    # Components
│   │   ├── providers/  # State management
│   │   └── services/   # API services
│   └── pubspec.yaml
│
└── start_all_services.ps1
```

## 🤝 Contributing

1. Fork the repo
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🔗 Links

- Documentation: [legalai-docs](https://github.com/yourname/legalai-docs)
- Issues: [GitHub Issues](https://github.com/yourname/legalai-app/issues)
- API Docs: http://localhost:8000/docs

## ⚠️ Disclaimer

This system is for assistance only and does not replace professional legal advice.

---

**Version:** 2.0  
**Last Updated:** March 2026  
**Status:** ✅ Production Ready
