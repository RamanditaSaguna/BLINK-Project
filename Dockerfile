# 1. Gunakan Base Image Python (Linux)
FROM python:3.10-slim

# 2. Set Working Directory
WORKDIR /app

# 3. Install System Tools (curl, git, build-essentials untuk compile library) & Node.js
# Kita pakai script setup NodeSource untuk dapat Node versi terbaru (v20)
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# ----------------------------------------------------
# A. SETUP BACKEND PYTHON (RAG ENGINE)
# ----------------------------------------------------
# Copy requirements dulu biar caching layer docker efisien
COPY backend/requirements.txt ./backend/requirements.txt

# Install Python Dependencies
WORKDIR /app/backend
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh kode backend Python
COPY backend/ ./

# ----------------------------------------------------
# B. SETUP BACKEND APP NODE.JS (GATEWAY)
# ----------------------------------------------------
WORKDIR /app/backend-app

# Copy package.json
COPY backend-app/package.json ./

# Install Node Dependencies
RUN npm install

# Copy seluruh kode backend Node
COPY backend-app/ ./

# ----------------------------------------------------
# C. SETUP OLLAMA (Local LLM inside Container)
# ----------------------------------------------------
# Catatan: Di RunPod, lebih baik install Ollama saat runtime atau pakai Template Ollama.
# Tapi untuk pembelajaran "All-in-One", kita coba install script binary-nya.
RUN curl -fsSL https://ollama.com/install.sh | sh

# ----------------------------------------------------
# D. FINAL CONFIGURATION
# ----------------------------------------------------
WORKDIR /app

# Copy Script Start (untuk jalanin 3 layanan sekaligus: Ollama, Python, Node)
COPY start.sh ./
RUN chmod +x start.sh

# Expose Port (Documenting only, RunPod maps this via UI)
# 3000: Node.js (Main Entry)
# 8000: Python (Internal API, but exposed just in case)
EXPOSE 3000 8000

# Perintah saat container nyala
CMD ["./start.sh"]
