from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ollama_url: str = "http://localhost:11434"
    qdrant_url: str = "http://localhost:6333"
    collection: str = "mevzuat"
    embed_model: str = "bge-m3"          # çok dilli, 1024 boyut, Türkçe'de iyi
    embed_dim: int = 1024
    llm_model: str = "qwen2.5:7b-instruct"
    prompt_version: str = "v1"
    chunks_path: str = "data/chunks.jsonl"


settings = Settings()
