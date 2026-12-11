"""Python SDK client for a running Open Brain Runtime server."""

from __future__ import annotations

from typing import Any

import httpx


class BrainClient:
    """Thin httpx wrapper over the local REST API."""

    def __init__(self, base_url: str = "http://127.0.0.1:11435", timeout: float = 600.0):
        self._client = httpx.Client(base_url=base_url, timeout=timeout)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> BrainClient:
        return self

    def __exit__(self, *_) -> None:
        self.close()

    def version(self) -> dict[str, str]:
        return self._client.get("/api/version").json()

    def health(self) -> dict[str, Any]:
        return self._client.get("/api/health").json()

    def list_models(self) -> list[dict[str, Any]]:
        return self._client.get("/api/models").json()

    def get_model(self, model_id: str) -> dict[str, Any]:
        return self._client.get(f"/api/models/{model_id}").json()

    def load(self, model_id: str, device: str = "auto") -> dict[str, Any]:
        return self._client.post(f"/api/models/{model_id}/load", params={"device": device}).json()

    def unload(self, model_id: str) -> dict[str, Any]:
        return self._client.post(f"/api/models/{model_id}/unload").json()

    def encode(
        self,
        model: str,
        path: str,
        modality: str | None = None,
        **params: Any,
    ) -> dict[str, Any]:
        """Run encode on a recording file. Returns metadata + output shape/dtype
        (raw tensors stay server-side; use the Python SDK in-process for tensors)."""
        body = {
            "model": model,
            "input": {"path": path},
            "modality": modality,
            "params": params,
        }
        resp = self._client.post("/api/encode", json=body)
        resp.raise_for_status()
        return resp.json()
