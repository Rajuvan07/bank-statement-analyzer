#!/bin/bash

echo "🏦 Bank Statement Hub - Automated Setup"
echo "======================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

echo "✅ Prerequisites check passed"

# Setup backend
echo "📦 Setting up backend..."
cd backend
cp .env.example .env
python3 -m pip install -r requirements.txt
cd ..

# Setup frontend
echo "🎨 Setting up frontend..."
cd frontend
cp .env.example .env
npm install
cd ..

# Make CLI executable
echo "💻 Setting up CLI..."
chmod +x cli/bsh

# Create data directories
echo "📁 Creating directories..."
mkdir -p data/uploads
mkdir -p data/results

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Start MongoDB: mongod --dbpath ./data/db"
echo "2. Run the application: ./run.sh"
echo "3. Open http://localhost:3000 in your browser"
echo ""
echo "Or use Docker: docker-compose up --build"