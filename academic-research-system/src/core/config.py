from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict


PROJECT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = PROJECT_DIR.parent


@dataclass
class SearchConfig:
    max_results_per_source: int = 5
    timeout_seconds: int = 20
    max_retries: int = 2
    tavily_api_key: str = ""


@dataclass
class ModelConfig:
    path: str = str(WORKSPACE_DIR / "qwen2.5-1.5b_paper_analysis_merged")
    enabled: bool = True
    allow_fallback: bool = True
    device: str = "auto"
    max_new_tokens: int = 700
    temperature: float = 0.1


@dataclass
class APIConfig:
    enabled: bool = True
    allow_fallback: bool = True
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-chat"
    api_key: str = ""
    timeout_seconds: int = 90
    max_retries: int = 5
    retry_backoff_seconds: float = 1.0
    planner_max_tokens: int = 1000
    writer_max_tokens: int = 4000
    temperature: float = 0.2


@dataclass
class RagConfig:
    knowledge_base_path: str = str(WORKSPACE_DIR / "data" / "knowledge_base")
    persist_directory: str = str(PROJECT_DIR / "data" / "chroma_db")
    collection_name: str = "academic_knowledge"
    embedding_model: str = "BAAI/bge-m3"
    backend: str = "auto"
    chunk_size: int = 500
    chunk_overlap: int = 100
    top_k: int = 5


@dataclass
class OutputConfig:
    directory: str = str(PROJECT_DIR / "outputs")
    filename: str = "report.md"


@dataclass
class AppConfig:
    search: SearchConfig = field(default_factory=SearchConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    api: APIConfig = field(default_factory=APIConfig)
    rag: RagConfig = field(default_factory=RagConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    max_papers_to_analyze: int = 6

    @classmethod
    def load(cls, path: str | Path | None = None) -> "AppConfig":
        config = cls()
        config_path = Path(path) if path else PROJECT_DIR / "config.yaml"
        try:
            from dotenv import load_dotenv

            load_dotenv(PROJECT_DIR / ".env")
        except ImportError:
            pass
        if config_path.exists():
            try:
                import yaml

                raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
                _apply_mapping(config, raw)
            except ImportError:
                # Defaults are deliberately complete so the lightweight MVP can run
                # before optional dependencies are installed.
                pass
        config.search.tavily_api_key = os.getenv(
            "TAVILY_API_KEY", config.search.tavily_api_key
        )
        config.api.api_key = (
            os.getenv("DEEPSEEK_API_KEY")
            or os.getenv("LLM_API_KEY")
            or os.getenv("DASHSCOPE_API_KEY")
            or config.api.api_key
        )
        config.api.base_url = (
            os.getenv("DEEPSEEK_BASE_URL")
            or os.getenv("LLM_BASE_URL")
            or config.api.base_url
        )
        config.api.model = (
            os.getenv("DEEPSEEK_MODEL")
            or os.getenv("LLM_MODEL")
            or config.api.model
        )
        return config


def _apply_mapping(config: AppConfig, raw: Dict[str, Any]) -> None:
    for section in ("search", "model", "api", "rag", "output"):
        values = raw.get(section, {})
        target = getattr(config, section)
        if isinstance(values, dict):
            for key, value in values.items():
                if section == "api" and key == "api_key":
                    continue
                if hasattr(target, key):
                    setattr(target, key, value)
    if "max_papers_to_analyze" in raw:
        config.max_papers_to_analyze = int(raw["max_papers_to_analyze"])
