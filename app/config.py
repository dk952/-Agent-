"""Configuration management for multi-agent-ops system."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)


class LLMConfig:
    """LLM provider configuration."""

    provider: str = ""

    api_key: str = ""
    api_base: str = ""
    model: str = ""

    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 120

    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "deepseek").lower()

        # DeepSeek
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.deepseek_api_base = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com/v1")
        self.deepseek_model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

        # OpenAI
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o")

        # Qwen
        self.qwen_api_key = os.getenv("QWEN_API_KEY", "")
        self.qwen_api_base = os.getenv("QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.qwen_model = os.getenv("QWEN_MODEL", "qwen-plus")

        # Ollama
        self.ollama_api_base = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

        # Chroma
        self.chroma_persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")

    @property
    def active_config(self) -> dict:
        """Get the active provider's configuration."""
        if self.provider == "deepseek":
            return {
                "api_key": self.deepseek_api_key,
                "api_base": self.deepseek_api_base,
                "model": self.deepseek_model,
            }
        elif self.provider == "openai":
            return {
                "api_key": self.openai_api_key,
                "api_base": self.openai_api_base,
                "model": self.openai_model,
            }
        elif self.provider == "qwen":
            return {
                "api_key": self.qwen_api_key,
                "api_base": self.qwen_api_base,
                "model": self.qwen_model,
            }
        elif self.provider == "ollama":
            return {
                "api_key": "ollama",
                "api_base": self.ollama_api_base,
                "model": self.ollama_model,
            }
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    @property
    def is_configured(self) -> bool:
        """Check if the active provider has necessary config."""
        cfg = self.active_config
        return bool(cfg.get("api_key") and cfg.get("api_base") and cfg.get("model"))


# Global singleton
settings = LLMConfig()
