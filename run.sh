#!/bin/bash

# Project Startup Script for Secure File Sharing System

# Function to handle cleanup on exit
cleanup() {
    echo ""
    echo "Stopping all services..."
    # Kill all background processes started by this script
    kill $(jobs -p) 2>/dev/null
    exit
}

# Trap Ctrl+C and script exit
trap cleanup SIGINT SIGTERM EXIT

echo "========================================"
echo "   SECURE FILE SHARING SYSTEM SETUP"
echo "========================================"

# 0. Environment Checks
echo "Checking environment..."

if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null; then
    echo "Error: Python is not installed or not in PATH."
    exit 1
fi

if ! command -v npm &> /dev/null; then
    echo "Error: npm is not installed or not in PATH."
    exit 1
fi

# 1. Backend Setup
echo ""
echo "--- 1. Backend Setup ---"

# Create virtual environment if it doesn't exist
if [ ! -d "backend/venv" ]; then
    echo "Creating Python virtual environment..."
    python -m venv backend/venv || python3 -m venv backend/venv
fi

# Activate virtual environment
if [ -f "backend/venv/Scripts/activate" ]; then
    source backend/venv/Scripts/activate
elif [ -f "backend/venv/bin/activate" ]; then
    source backend/venv/bin/activate
else
    echo "Error: Could not find virtual environment activation script."
    exit 1
fi

# Install/Update requirements
echo "Checking backend dependencies..."
pip install -q -r backend/requirements.txt

# Database Connectivity Check (Optional but recommended)
echo "Verifying database connection..."
# This is a simple check using python to see if we can connect
python -c "
import asyncio
import sys
from backend.app.db.session import engine
async def check():
    try:
        async with engine.connect() as conn:
            await conn.execute('SELECT 1')
        print('Database connection successful.')
    except Exception as e:
        print(f'Database connection failed: {e}')
        print('Please ensure PostgreSQL is running and the database \"secure_file_sharing\" exists.')
        sys.exit(1)
asyncio.run(check())
" || { echo "Database check failed. Please fix the database setup before continuing."; exit 1; }

# Start Backend in background
echo "Starting Backend API (FastAPI)..."
export PYTHONPATH=$PYTHONPATH:.
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload &

# 2. Frontend Setup
echo ""
echo "--- 2. Frontend Setup ---"
cd frontend

# Install dependencies if node_modules is missing
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies (this may take a minute)..."
    npm install
fi

# Start Frontend
echo "Starting Frontend Development Server (Vite)..."
npm run dev -- --port 3000 &

# Wait for background processes
wait
