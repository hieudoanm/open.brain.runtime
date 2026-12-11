"""Runtime configuration and filesystem layout."""

from __future__ import annotations

import os
from pathlib import Path

DEFAULT_ROOT = Path.home() / ".open-brain"


class Config:
    """User-level configuration. Everything lives under one root directory."""

    def __init__(self, root: Path | None = None) -> None:
        env = os.environ.get("OPEN_BRAIN_HOME")
        self.root = Path(env) if env else (root or DEFAULT_ROOT)

    @property
    def config_file(self) -> Path:
        return self.root / "config.yaml"

    @property
    def models_dir(self) -> Path:
        return self.root / "models"

    @property
    def cache_dir(self) -> Path:
        return self.root / "cache"

    @property
    def logs_dir(self) -> Path:
        return self.root / "logs"

    @property
    def state_file(self) -> Path:
        return self.root / "runtime-state.json"

    @property
    def registry_file(self) -> Path:
        return self.models_dir / "registry.json"

    def ensure_dirs(self) -> None:
        for d in (self.models_dir, self.cache_dir, self.logs_dir):
            d.mkdir(parents=True, exist_ok=True)
