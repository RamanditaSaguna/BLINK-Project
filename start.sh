#!/bin/bash
set -e

# Function to install dependencies if missing
install_deps() {
    echo "--- CHECKING DEPENDENCIES ---"
    
    # 1. System Tools
    if ! command -v git &> /dev/null; then
        echo "Installing System Tools..."
        apt-get update && apt-get install -y curl git build-essential zstd nodejs npm
    fi

    # 2. Python Deps
    if [ -f "backend/requirements.txt" ]; then
        echo "Installing Python Dependencies..."
        pip install -r backend/requirements.txt
    fi

    # 3. Node Deps
    if [ -d "backend-app" ] && [ ! -d "backend-app/node_modules" ]; then
        echo "Installing Node.js Dependencies..."
        cd backend-app && npm install && cd ..
    fi

    # 4. Ollama
    if ! command -v ollama &> /dev/null; then
        echo "Installing Ollama..."
        curl -fsSL https://ollama.com/install.sh | sh
    fi
}

# Run Install
install_deps

echo "--- STARTING BLINK BACKEND SERVICES ---"

# 1. Start Ollama (Background)
echo "[1/3] Starting Ollama..."
if ! pgrep -x "ollama" > /dev/null; then
    ollama serve > /var/log/ollama.log 2>&1 &
    sleep 5
else
    echo "Ollama already running."
fi

# 2. Start Python RAG Engine (Background)
echo "[2/3] Starting Python RAG Engine..."
cd backend
if ! pgrep -f "uvicorn main:app" > /dev/null; then
    uvicorn main:app --host 0.0.0.0 --port 8000 > /var/log/python_backend.log 2>&1 &
    sleep 2
else
    echo "Python Backend already running."
fi
cd ..

# 3. Start Node.js API Gateway (Foreground)
echo "[3/3] Starting Node.js Gateway..."
cd backend-app
exec node server.js