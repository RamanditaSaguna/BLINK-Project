import uvicorn
from fastapi import FastAPI
from src.api.v1 import admin, chat, auth
from src.core.config import settings
from src.core.logging import setup_logging

# Setup logging
setup_logging()

app = FastAPI(title="RAG Corporate Backend")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"], # Allow Frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])

@app.get("/")
def read_root():
    return {"message": "Welcome to RAG Corporate Backend"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
