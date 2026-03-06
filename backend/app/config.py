import shutil

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///jehuty.db"
    claude_cli_path: str = shutil.which("claude") or "claude"
    default_model_haiku: str = "claude-haiku-4-5"
    default_model_sonnet: str = "claude-sonnet-4-6"
    default_model_opus: str = "claude-opus-4-6"
    archive_days: int = 10
    archive_cron_hour: int = 2
    host: str = "0.0.0.0"
    port: int = 8001

    # RAG (ChromaDB + fastembed)
    chromadb_persist_dir: str = "chromadb_data"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    rag_top_k: int = 10
    rag_similarity_threshold: float = 0.3

    # SAM.gov Opportunity Radar
    sam_api_key: str = ""
    sam_sync_enabled: bool = False
    sam_sync_interval_hours: int = 12

    class Config:
        env_prefix = "JEHUTY_"


settings = Settings()


# ---------------------------------------------------------------------------
# Model catalog — all available Claude models with pricing & metadata
# Pricing is per 1M tokens (USD)
# ---------------------------------------------------------------------------

MODEL_INFO: dict[str, dict] = {
    # --- Current (Recommended) ---
    "claude-opus-4-6": {
        "name": "Claude Opus 4.6",
        "category": "recommended",
        "description": "Most intelligent — complex reasoning, code generation, agents",
        "input_cost": 5.00,
        "output_cost": 25.00,
        "context": "200K (1M beta)",
        "max_output": "128K",
    },
    "claude-sonnet-4-6": {
        "name": "Claude Sonnet 4.6",
        "category": "recommended",
        "description": "Best speed-to-intelligence ratio, balanced performance",
        "input_cost": 3.00,
        "output_cost": 15.00,
        "context": "200K (1M beta)",
        "max_output": "64K",
    },
    "claude-haiku-4-5": {
        "name": "Claude Haiku 4.5",
        "category": "recommended",
        "description": "Fastest & cheapest — simple tasks, classification, triage",
        "input_cost": 1.00,
        "output_cost": 5.00,
        "context": "200K",
        "max_output": "64K",
    },
    # --- Legacy (Still Active) ---
    "claude-opus-4-5": {
        "name": "Claude Opus 4.5",
        "category": "legacy",
        "description": "Previous flagship — strong reasoning, extended thinking",
        "input_cost": 3.00,
        "output_cost": 15.00,
        "context": "200K",
        "max_output": "64K",
    },
    "claude-opus-4-1": {
        "name": "Claude Opus 4.1",
        "category": "legacy",
        "description": "Older Opus — reliable general purpose",
        "input_cost": 3.00,
        "output_cost": 15.00,
        "context": "200K",
        "max_output": "64K",
    },
    "claude-sonnet-4-5": {
        "name": "Claude Sonnet 4.5",
        "category": "legacy",
        "description": "Previous generation Sonnet — good balance",
        "input_cost": 3.00,
        "output_cost": 15.00,
        "context": "200K",
        "max_output": "64K",
    },
    "claude-sonnet-4-0": {
        "name": "Claude Sonnet 4",
        "category": "legacy",
        "description": "Older Sonnet — cost-effective for routine tasks",
        "input_cost": 3.00,
        "output_cost": 15.00,
        "context": "200K",
        "max_output": "64K",
    },
    "claude-opus-4-0": {
        "name": "Claude Opus 4",
        "category": "legacy",
        "description": "Original Opus 4 — solid reasoning",
        "input_cost": 3.00,
        "output_cost": 15.00,
        "context": "200K",
        "max_output": "64K",
    },
    "claude-3-haiku-20240307": {
        "name": "Claude Haiku 3",
        "category": "legacy",
        "description": "Original Haiku — ultra-fast, very cheap",
        "input_cost": 0.25,
        "output_cost": 1.25,
        "context": "200K",
        "max_output": "4K",
    },
}

VALID_MODEL_IDS = list(MODEL_INFO.keys())

# Mapping from old tier names to current model IDs (for migration)
TIER_TO_MODEL: dict[str, str] = {
    "opus": "claude-opus-4-6",
    "sonnet": "claude-sonnet-4-6",
    "haiku": "claude-haiku-4-5",
    "auto": "claude-opus-4-6",
}
