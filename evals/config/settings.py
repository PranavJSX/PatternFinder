import os
from pydantic import BaseModel, Field

class EvalSettings(BaseModel):
    base_url: str = Field(
        default_factory=lambda: os.getenv(
            "PATTERNFINDER_BASE_URL", "https://patternfinder.onrender.com/",
        ).rstrip("/")
    )
    timeout_seconds: float = float(os.getenv("EVAL_TIMEOUT_SECONDS", "45.0"))
    max_retries: int = int(os.getenv("EVAL_MAX_RETRIES", "2"))
