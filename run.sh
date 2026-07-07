#!/bin/bash
echo "Starting OCR API Server..."
echo "Activating virtual environment..."
source venv/Scripts/activate

echo "Running Uvicorn server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
