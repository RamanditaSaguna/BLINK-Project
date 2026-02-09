#!/bin/bash

# 1. Start Ollama Server (Background)
echo "Starting Ollama..."
ollama serve &

# Tunggu Ollama bangun (sleep 5 detik)
sleep 5

# Opsional: Pull Model otomatis jika belum ada (Memakan waktu & kuota saat deploy)
# echo "Pulling Qwen Model..."
# ollama pull qwen2.5:3b  <-- Hapus pagarnya jika ingin otomatis download model setiap deploy (NOT RECOMMENDED for fast start)
# Lebih baik modelnya di-mount via Volume RunPod.

# 2. Start Python Backend (Background)
echo "Starting Python RAG Backend..."
cd /app/backend
uvicorn main:app --host 0.0.0.0 --port 8000 &

# Tunggu Python (sleep 5 detik)
sleep 5

# 3. Start Node.js Backend (Foreground - biar container gak mati)
echo "Starting Node.js App Gateway..."
cd /app/backend-app
# Pastikan server.js pakai IP 127.0.0.1 atau localhost, karena di dalam container mereka satu rumah.
node server.js
