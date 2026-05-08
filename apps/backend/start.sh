#!/bin/bash
# Instant Analysis Backend Startup Script for Linux/macOS

echo "Creating virtual environment if it doesn't exist..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting backend server on http://127.0.0.1:8000"
echo "Swagger UI: http://127.0.0.1:8000/docs"
echo ""
python -m uvicorn app.main:app --reload --port 8000
