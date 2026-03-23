# 🚀 Setup Guide - LegalAI App

## 📋 Prerequisites

- Python 3.10+
- PostgreSQL 12+
- Flutter 3.0+
- Groq API Key (get from https://console.groq.com)

## 🗄️ Database Setup

### Step 1: Create Database

```bash
psql -U postgres
```

```sql
CREATE DATABASE legalai_db;
\q
```

### Step 2: Run Migrations

Clone the docs repo to get SQL files:

```bash
git clone https://github.com/yourname/legalai-docs
cd legalai-docs/Database-Design
```

Run SQL scripts:

```bash
psql -U postgres -d legalai_db -f 01_CREATE_DATABASE.sql
psql -U postgres -d legalai_db -f 02_TABLES_DETAIL.sql
psql -U postgres -d legalai_db -f 03_INDEXES.sql
psql -U postgres -d legalai_db -f 04_TRIGGERS.sql
psql -U postgres -d legalai_db -f 10_DYNAMIC_RULES_TABLES.sql
```

## 🐍 Backend Setup

### Step 1: Navigate to backend

```bash
cd legalai-app/backend
```

### Step 2: Create virtual environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` file:

```env
# Database
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/legalai_db

# API Keys
GROQ_API_KEY=your_groq_api_key_here

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=http://localhost:5000,http://localhost:3000
```

### Step 5: Test connection

```bash
python test_connection.py
```

Should see: "✓ Database connection successful!"

### Step 6: Run backend

```bash
python main.py
```

Backend runs at: http://localhost:8000
API Docs: http://localhost:8000/docs

## 🎨 Frontend Setup

### Step 1: Navigate to frontend

```bash
cd legalai-app/frontend
```

### Step 2: Install dependencies

```bash
flutter pub get
```

### Step 3: Configure API endpoint

Check `lib/core/config/api_config.dart`:

```dart
class ApiConfig {
  static const String baseUrl = 'http://localhost:8000';
}
```

### Step 4: Run frontend

```bash
flutter run -d chrome --web-port 5000
```

Frontend runs at: http://localhost:5000

## 🎯 Quick Start (Automated)

Use the automated script:

```powershell
# Windows
.\start_all_services.ps1
```

This will:
1. Check/start Ollama (if needed)
2. Start backend API
3. Start frontend
4. Open browser

## ✅ Verification

### 1. Check Backend

Visit: http://localhost:8000/docs

You should see FastAPI Swagger UI.

### 2. Check Frontend

Visit: http://localhost:5000

You should see the login screen.

### 3. Create Test User

```bash
cd backend
python create_test_user.py
```

Default credentials:
- Email: admin@legalai.com
- Password: admin123

### 4. Test Upload

1. Login with test user
2. Go to Upload page
3. Upload a .docx contract
4. Wait for AI analysis

## 🐛 Troubleshooting

### Backend Issues

**Error: "Database connection failed"**
```bash
# Check PostgreSQL is running
psql -U postgres -l

# Check DATABASE_URL in .env
cat backend/.env
```

**Error: "GROQ_API_KEY not found"**
```bash
# Add your API key to .env
echo "GROQ_API_KEY=your_key_here" >> backend/.env
```

**Error: "Module not found"**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Frontend Issues

**Error: "flutter: command not found"**
```bash
# Install Flutter
# https://docs.flutter.dev/get-started/install
```

**Error: "Failed to load API"**
```bash
# Check backend is running
curl http://localhost:8000/api/ai/health

# Check API URL in api_config.dart
```

**Error: "Chrome not found"**
```bash
# Run on different browser
flutter run -d edge
flutter run -d firefox
```

## 📦 Optional: Setup Vector Database

For RAG functionality, you need legal documents:

```bash
# Clone docs repo
git clone https://github.com/yourname/legalai-docs

# Navigate to Data
cd legalai-docs/Data

# Install dependencies
pip install -r requirements.txt

# Download legal documents
cd scripts
python download_legal_docs.py

# Create vector store
python create_vectorstore.py
```

## 🔄 Update

### Update Backend

```bash
cd backend
git pull
pip install -r requirements.txt
python main.py
```

### Update Frontend

```bash
cd frontend
git pull
flutter pub get
flutter run -d chrome
```

## 📝 Next Steps

1. ✅ Setup complete
2. Login with test user
3. Upload a contract
4. Explore features
5. Read documentation: [legalai-docs](https://github.com/yourname/legalai-docs)

## 🆘 Need Help?

- Documentation: [legalai-docs](https://github.com/yourname/legalai-docs)
- Issues: [GitHub Issues](https://github.com/yourname/legalai-app/issues)
- API Docs: http://localhost:8000/docs

---

**Setup Time:** ~15 minutes  
**Difficulty:** Medium  
**Status:** ✅ Ready to use
