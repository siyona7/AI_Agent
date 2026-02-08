# 🚀 Quick Start Guide

## Problem: "Research failed: No search results found"

**Solution**: The system needs API keys to work. You're currently in **Demo Mode**.

---

## Option 1: Quick Demo (No API Keys Required)

The system now works in **Demo Mode** with mock data:

1. **Start Backend**:
   ```bash
   cd backend
   python -m uvicorn main:app --reload
   ```
   You'll see: `🎭 Using demo mode (no API keys found)`

2. **Start Frontend**:
   ```bash
   cd frontend
   npm start
   ```

3. **Test with**: "ozone layer affects humans"
   - Works with demo data
   - Shows full pipeline functionality

---

## Option 2: Full Setup (API Keys Required)

### Get API Keys:

1. **Tavily API** (Recommended):
   - Go to: https://tavily.com/
   - Sign up for free tier
   - Get API key

2. **OpenAI API** (For summarization):
   - Go to: https://platform.openai.com/
   - Create account
   - Get API key

### Easy Setup:

Run the setup script:
```bash
python setup.py
```

This will:
- Guide you through API key setup
- Create `.env` file automatically
- Show next steps

### Manual Setup:

1. **Create .env file**:
   ```bash
   cd backend
   cp .env.example .env
   ```

2. **Edit .env** and add:
   ```
   TAVILY_API_KEY=your_tavily_key_here
   OPENAI_API_KEY=your_openai_key_here
   ```

3. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Start servers** (see Option 1)

---

## Option 3: One-Click Start (Windows)

```bash
start.bat
```

For Mac/Linux:
```bash
chmod +x start.sh
./start.sh
```

---

## 🔍 Troubleshooting

### Check System Status:
```bash
cd backend
python diagnose.py
```

### Test Demo Mode:
```bash
cd backend
python demo_mode.py
```

### Common Issues:

1. **"No search results found"**
   - ✅ Use demo mode first to test
   - ✅ Check API keys are in `backend/.env`
   - ✅ Verify API key validity

2. **Backend won't start**
   - ✅ Install dependencies: `pip install -r requirements.txt`
   - ✅ Check Python version (3.8+)

3. **Frontend errors**
   - ✅ Install dependencies: `npm install`
   - ✅ Check Node.js version (16+)

---

## 🎯 Test Queries

**Good for testing:**
- "ozone layer affects humans"
- "climate change impact"
- "renewable energy developments"
- "artificial intelligence ethics"

**Current Status:**
- ✅ Backend: Working in Demo Mode
- ✅ Frontend: Ready
- ⚠️  API Keys: Need configuration for real search

---

## 📞 Need Help?

1. **Run diagnosis**: `python backend/diagnose.py`
2. **Check health**: http://localhost:8000/health
3. **View API docs**: http://localhost:8000/docs

The system is **fully functional** - just needs API keys for real web search!
