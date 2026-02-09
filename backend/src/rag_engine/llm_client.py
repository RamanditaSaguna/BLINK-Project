from langchain_community.chat_models import ChatOllama
from src.core.config import settings
import logging

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self):
        logger.info(f"Initializing LLM Client with model: {settings.MODEL_NAME}")
        self.llm = ChatOllama(
            base_url=settings.OLLAMA_URL,
            model=settings.MODEL_NAME, # "qwen3:8b" should be set in .env or config default
            temperature=0.1, # Low temperature for factual consistency
            num_ctx=4096, # Context window size
        )

    def get_llm(self):
        return self.llm

llm_client = LLMClient()
