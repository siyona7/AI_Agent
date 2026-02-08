#!/bin/bash

# Autonomous Web Research Agent - Startup Script

echo "🚀 Starting Autonomous Web Research Agent..."
echo ""

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Check for required API keys
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Warning: backend/.env file not found"
    echo "📝 Please copy backend/.env.example to backend/.env and add your API keys"
    echo ""
    echo "Required API keys:"
    echo "  - TAVILY_API_KEY (or SERPAPI_KEY)"
    echo "  - OPENAI_API_KEY"
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start backend
echo "🔧 Starting backend server..."
cd backend
if command -v uvicorn &> /dev/null; then
    uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!
    echo "✅ Backend started on http://localhost:8000"
    echo "📚 API docs available at http://localhost:8000/docs"
else
    echo "❌ Error: uvicorn not found. Please install backend dependencies:"
    echo "   cd backend && pip install -r requirements.txt"
    exit 1
fi

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 3

# Check backend health
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend is healthy"
else
    echo "❌ Backend health check failed"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Start frontend
echo "🎨 Starting frontend application..."
cd ../frontend
if command -v npm &> /dev/null; then
    npm start &
    FRONTEND_PID=$!
    echo "✅ Frontend starting on http://localhost:3000"
else
    echo "❌ Error: npm not found. Please install Node.js and frontend dependencies:"
    echo "   cd frontend && npm install"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo ""
echo "🎉 Application is starting up!"
echo ""
echo "📍 URLs:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "🛑 To stop: Press Ctrl+C or run: kill $BACKEND_PID $FRONTEND_PID"
echo ""

# Wait for user interrupt
trap 'echo ""; echo "🛑 Shutting down..."; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0' INT

# Keep script running
wait
