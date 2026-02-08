@echo off
REM Autonomous Web Research Agent - Startup Script for Windows

echo 🚀 Starting Autonomous Web Research Agent...
echo.

REM Check if we're in the right directory
if not exist "backend" (
    echo ❌ Error: Please run this script from the project root directory
    pause
    exit /b 1
)

if not exist "frontend" (
    echo ❌ Error: Please run this script from the project root directory
    pause
    exit /b 1
)

REM Check for required API keys
if not exist "backend\.env" (
    echo ⚠️  Warning: backend\.env file not found
    echo 📝 Please copy backend\.env.example to backend\.env and add your API keys
    echo.
    echo Required API keys:
    echo   - TAVILY_API_KEY ^(or SERPAPI_KEY^)
    echo   - OPENAI_API_KEY
    echo.
    set /p continue="Continue anyway? (y/N): "
    if /i not "%continue%"=="y" exit /b 1
)

REM Start backend
echo 🔧 Starting backend server...
cd backend

REM Check if uvicorn is available
python -c "import uvicorn" 2>nul
if errorlevel 1 (
    echo ❌ Error: uvicorn not found. Please install backend dependencies:
    echo    cd backend && pip install -r requirements.txt
    pause
    exit /b 1
)

start "Backend Server" cmd /k "uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo ✅ Backend started on http://localhost:8000
echo 📚 API docs available at http://localhost:8000/docs

REM Wait for backend to start
echo ⏳ Waiting for backend to start...
timeout /t 3 /nobreak > nul

REM Check backend health
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ❌ Backend health check failed
    pause
    exit /b 1
)

echo ✅ Backend is healthy

REM Start frontend
echo 🎨 Starting frontend application...
cd ..\frontend

REM Check if npm is available
npm --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Error: npm not found. Please install Node.js and frontend dependencies:
    echo    cd frontend && npm install
    pause
    exit /b 1
)

start "Frontend Application" cmd /k "npm start"
echo ✅ Frontend starting on http://localhost:3000

echo.
echo 🎉 Application is starting up!
echo.
echo 📍 URLs:
echo    Frontend: http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Documentation: http://localhost:8000/docs
echo.
echo 🛑 To stop: Close the terminal windows or press Ctrl+C in each window
echo.

pause
