import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Config:
    port: int
    client_origin: str
    public_base_url: str
    # Groq exposes an OpenAI-compatible API. Any OpenAI-compatible provider works by changing these three values.
    llm_key: str
    llm_base_url: str
    llm_model: str
    gemini_key: str
    gemini_base_url: str
    gemini_model: str
    github_token: str
    build_step_delay_ms: int
    data_dir: Path
    published_dir: Path


_port = int(os.getenv("PORT", "4000"))

config = Config(
    port=_port,
    client_origin=os.getenv("CLIENT_ORIGIN", "http://localhost:5173"),
    public_base_url=os.getenv("PUBLIC_BASE_URL", f"http://localhost:{_port}"),
    llm_key=os.getenv("GROQ_API_KEY", ""),
    llm_base_url=os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1"),
    llm_model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    # Resume parsing uses Gemini (free tier) when GEMINI_API_KEY is set, through Google's OpenAI-compatible endpoint.
    gemini_key=os.getenv("GEMINI_API_KEY", ""),
    gemini_base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
    gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    github_token=os.getenv("GITHUB_TOKEN", ""),
    build_step_delay_ms=int(os.getenv("BUILD_STEP_DELAY_MS", "450")),
    data_dir=BASE_DIR / "data",
    published_dir=BASE_DIR / "published",
)

has_llm = len(config.llm_key) > 0
has_gemini = len(config.gemini_key) > 0
