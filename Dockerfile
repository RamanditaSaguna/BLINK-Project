# ==========================================
# STAGE 1: Python Backend (RAG Engine)
# ==========================================
FROM python:3.10-slim AS backend-build

WORKDIR /app/backend

# Install system dependencies for Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy Python Code
COPY backend/ .

# ==========================================
# STAGE 2: Node.js Backend (Gateway)
# ==========================================
FROM node:20-slim AS node-build

WORKDIR /app/backend-app

# Install Node dependencies
COPY backend-app/package.json .
RUN npm install --production

# Copy Node Code
COPY backend-app/ .

# ==========================================
# STAGE 3: Final Production Image
# ==========================================
FROM python:3.10-slim

WORKDIR /app

# Install Runtime Dependencies (Node.js, curl, git, zstd for Ollama)
# Note: Added 'npm' explicitly if needed, but nodejs usually includes it.
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    git \
    zstd \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Install Ollama (AI Model Runner)
RUN curl -fsSL https://ollama.com/install.sh | sh

# Copy Python Environment & Code from Stage 1
COPY --from=backend-build /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=backend-build /usr/local/bin /usr/local/bin
COPY --from=backend-build /app/backend /app/backend

# Copy Node.js App from Stage 2
COPY --from=node-build /app/backend-app /app/backend-app

# Copy Start Script
COPY start.sh .
RUN chmod +x start.sh

# Environment Variables (Default)
ENV PORT=3000
ENV HOST=0.0.0.0
ENV PYTHON_API_URL=http://localhost:8000

# Expose Ports
EXPOSE 3000 8000

# Start Application
CMD ["./start.sh"]