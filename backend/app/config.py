from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "Vyapari POC"
    app_version: str = "0.1.0"
    database_url: str = f"sqlite+aiosqlite:///{BASE_DIR / 'vyapari.db'}"
    chroma_persist_dir: str = str(BASE_DIR / "chroma_data")
    embedding_model: str = "all-MiniLM-L6-v2"

    # LLM provider: "auto" | "openai" | "ollama" | "mock"
    # "auto" tries OpenAI → Ollama → mock in order
    llm_provider: str = "auto"
    openai_api_key: str | None = None
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
