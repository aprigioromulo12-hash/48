from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:1.5b"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash-lite"
    llm_timeout_seconds: float = 45.0
    noct_api_token: str = ""

    noct_api_host: str = "0.0.0.0"
    noct_api_port: int = 8000
    noct_max_tool_iterations: int = 5

    tavily_api_key: str = ""
    brave_api_key: str = ""
    enable_ddg_fallback: bool = True

    noct_rag_dir: Path = Path("./knowledge_base")
    noct_cache_dir: Path = Path("./.noct_cache")
    noct_cache_ttl_seconds: int = 3600
    noct_head_timeout_seconds: float = 4.0


settings = Settings()
