from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ollama_url: str = "http://localhost:11434"
    qdrant_url: str = "http://localhost:6333"
    collection: str = "mevzuat"
    embed_model: str = "bge-m3"          # çok dilli, 1024 boyut, Türkçe'de iyi
    embed_dim: int = 1024
    llm_model: str = "qwen2.5:7b-instruct"
    prompt_version: str = "v2"
    judge_model: str = "qwen2.5:14b-instruct"   # LLM hakem (Faz 4.4): cevap modelinden farklı ve büyük
    judge_prompt: str = "v1"
    chunks_path: str = "data/chunks.jsonl"


settings = Settings()


def chunks_path_for(collection: str) -> str:
    """Her Qdrant koleksiyonunun parçaları ayrı dosyada (BM25 aynı parçaları okusun).
    İlk koleksiyon 'mevzuat' geriye uyumluluk için data/chunks.jsonl'da kalır."""
    return settings.chunks_path if collection == "mevzuat" else f"data/chunks_{collection}.jsonl"
