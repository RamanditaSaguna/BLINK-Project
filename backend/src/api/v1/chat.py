from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from src.rag_engine.retriever import rag_engine
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class ChatRequest(BaseModel):
    query: str
    
class ChatResponse(BaseModel):
    answer: str
    source_documents: list = []

@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Chat endpoint for RAG.
    """
    if not request.query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
        
    try:
        response = rag_engine.ask(request.query)
        # rag_engine.ask now returns a dict
        return response 
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
