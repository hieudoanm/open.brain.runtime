"""Instantiate a model adapter from its manifest."""

from __future__ import annotations

import importlib

from open_brain_runtime.core.exceptions import ModelNotFoundError
from open_brain_runtime.models.base import BaseModelAdapter
from open_brain_runtime.models.manifest import ModelManifest


def load_adapter(manifest: ModelManifest, model_dir=None) -> BaseModelAdapter:
    """Import and instantiate the adapter class named in the manifest."""
    module_name = manifest.adapter.get("module")
    class_name = manifest.adapter.get("class")
    if not module_name or not class_name:
        raise ModelNotFoundError(f"Manifest '{manifest.id}' has no adapter configured.")
    module = importlib.import_module(module_name)
    cls = getattr(module, class_name)
    adapter = cls(model_dir=model_dir)
    adapter.manifest = manifest
    return adapter
