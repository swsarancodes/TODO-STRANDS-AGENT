#!/bin/bash
# Start the FastAPI server
echo "Starting TODO Strands Agent API Server..."
echo "Swagger UI will be available at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd "$(dirname "$0")"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
