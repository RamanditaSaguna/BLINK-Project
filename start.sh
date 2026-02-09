#!/bin/bash
set -e

echo "--- STARTING BLINK BACKEND SERVICES ---"

# 1. Start Ollama (Background)
echo "[1/3] Starting Ollama..."
ollama serve > /var/log/ollama.log 2>&1 &
sleep 5

# 2. Start Python RAG Engine (Background)
echo "[2/3] Starting Python RAG Engine..."
cd /app/backend
# Use uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 > /var/log/python_backend.log 2>&1 &
sleep 2

# 3. Start Node.js API Gateway (Foreground)
echo "[3/3] Starting Node.js Gateway..."
cd /app/backend-app
exec node server.js
