"""Model manifest: declarative description of a supported model."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


class Artifact(BaseModel):
    name: str
    source: Literal["huggingface", "url", "local"] = "huggingface"
    repository: str | None = None
    revision: str | None = None
    filename: str | None = None


class Requirements(BaseModel):
    python: str = ">=3.12"
    dependencies: list[str] = Field(default_factory=list)


class LicenseInfo(BaseModel):
    code: str = "unknown"
    weights: str = "unknown"


class ModelManifest(BaseModel):
    id: str
    name: str
    version: str = "latest"
    provider: str | None = None
    description: str | None = None

    source: dict[str, Any] = Field(default_factory=dict)
    architecture: dict[str, Any] = Field(default_factory=dict)

    modalities: list[str] = Field(default_factory=list)
    capabilities: list[str] = Field(default_factory=list)

    adapter: dict[str, str] = Field(default_factory=dict)
    artifacts: list[Artifact] = Field(default_factory=list)

    requirements: Requirements = Field(default_factory=Requirements)
    license: LicenseInfo = Field(default_factory=LicenseInfo)

    supported_devices: list[str] = Field(default_factory=lambda: ["cpu", "mps", "cuda"])
    status: Literal["stable", "experimental", "deprecated"] = "experimental"

    @classmethod
    def from_yaml(cls, path: Path) -> ModelManifest:
        return cls.model_validate(yaml.safe_load(path.read_text()))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ModelManifest:
        return cls.model_validate(data)

    def to_yaml(self) -> str:
        return yaml.safe_dump(self.model_dump(mode="json"), sort_keys=False)
