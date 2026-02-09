from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MODEL_NAME: str = "qwen:14b"
    MISTRAL_API_KEY: str = ""
    OLLAMA_URL: str = "http://localhost:11434"
    DB_URL: str = "sqlite:///./data/metadata.db"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
