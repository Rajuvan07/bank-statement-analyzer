#!/bin/bash

echo "🏦 Starting Bank Statement Hub..."
echo "================================"

# Check if MongoDB is running
if ! pgrep -x "mongod" > /dev/null; then
    echo "🗄️ Starting MongoDB..."
    mkdir -p data/db
    mongod --dbpath ./data/db --fork --logpath ./data/mongodb.log
    sleep 3
fi

# Start backend in background
echo "⚡ Starting backend server..."
cd backend
python3 -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 5

# Start frontend
echo "🎨 Starting frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo ""
echo "🎉 Bank Statement Hub is running!"
echo ""
echo "📱 Web Interface: http://localhost:3000"
echo "🔧 API Documentation: http://localhost:8001/docs"
echo "💻 CLI Usage: ./cli/bsh parse statement.pdf"
echo ""
echo "Press Ctrl+C to stop all services"

# Function to cleanup processes
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    pkill -f "mongod" 2>/dev/null
    echo "✅ All services stopped"
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for processes
wait