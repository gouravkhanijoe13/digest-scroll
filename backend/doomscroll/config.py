"""Runtime configuration, sourced from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass

# Default model for every pipeline stage. claude-opus-4-8 is the most capable
# Opus-tier model and is the strongest at following structured-output contracts,
# which is exactly what each stage depends on.
DEFAULT_MODEL = "claude-opus-4-8"


@dataclass(frozen=True)
class Settings:
    """Immutable view of the process configuration."""

    model: str = DEFAULT_MODEL
    cors_origins: tuple[str, ...] = ("http://localhost:5173",)

    @classmethod
    def from_env(cls) -> Settings:
        model = os.getenv("DOOMSCROLL_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
        raw_origins = os.getenv("DOOMSCROLL_CORS_ORIGINS", "")
        origins = tuple(o.strip() for o in raw_origins.split(",") if o.strip())
        return cls(
            model=model,
            cors_origins=origins or cls.cors_origins,
        )


settings = Settings.from_env()
