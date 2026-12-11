"""FastAPI application for Open Brain Runtime."""

from __future__ import annotations

import time
import uuid
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from open_brain_runtime import __version__
from open_brain_runtime.core.exceptions import OpenBrainError
from open_brain_runtime.core.runtime import BrainRuntime
from open_brain_runtime.data.formats import load_recording
from open_brain_runtime.models.manifest import ModelManifest


class EncodeRequest(BaseModel):
    model: str
    input: dict[str, Any] = Field(description="{path, format?} — recording file")
    modality: str | None = None
    task: Literal["encode"] = "encode"
    device: str = "auto"
    params: dict[str, Any] = Field(default_factory=dict)


def _tensor_meta(output: dict[str, Any]) -> dict[str, Any]:
    """Describe tensor output without serialising raw values."""
    tokens = output.get("tokens")
    shape = output.get("shape")
    dtype = output.get("dtype")
    if shape is None and tokens is not None:
        shape = list(tokens.shape)
        dtype = str(tokens.dtype)
    return {"shape": shape, "dtype": dtype}


def create_app(runtime: BrainRuntime | None = None) -> FastAPI:
    runtime = runtime or BrainRuntime()
    app = FastAPI(title="Open Brain Runtime", version=__version__)
    app.state.runtime = runtime

    @app.exception_handler(OpenBrainError)
    async def _open_brain_error(_: Request, exc: OpenBrainError):
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=400, content={"error": str(exc)})

    @app.get("/api/version")
    def version() -> dict[str, str]:
        return {"version": __version__}

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "loaded": runtime.loaded_ids()}

    @app.get("/api/models")
    def list_models() -> list[dict[str, Any]]:
        return [_model_json(m, runtime) for m in runtime.list_models()]

    @app.get("/api/models/{model_id}")
    def get_model(model_id: str) -> dict[str, Any]:
        try:
            return _model_json(runtime.get_model(model_id), runtime)
        except OpenBrainError as e:
            raise HTTPException(404, str(e)) from e

    @app.post("/api/models/{model_id}/load")
    def load_model(model_id: str, device: str = "auto") -> dict[str, Any]:
        try:
            handle = runtime.load(model_id, device=device)
        except OpenBrainError as e:
            raise HTTPException(400, str(e)) from e
        return {"model": model_id, "device": handle.device.resolved}

    @app.post("/api/models/{model_id}/unload")
    def unload_model(model_id: str) -> dict[str, str]:
        try:
            runtime.unload(model_id)
        except OpenBrainError as e:
            raise HTTPException(400, str(e)) from e
        return {"model": model_id, "status": "unloaded"}

    @app.post("/api/encode")
    def encode(req: EncodeRequest) -> dict[str, Any]:
        request_id = uuid.uuid4().hex[:12]
        started = time.perf_counter()
        try:
            path = req.input.get("path")
            if not path:
                raise HTTPException(422, "input.path is required")
            recording = load_recording(path, modality=req.modality)
            handle = runtime.load(req.model, device=req.device)
            result = handle.encode(recording, modality=req.modality, **req.params)
        except HTTPException:
            raise
        except OpenBrainError as e:
            raise HTTPException(400, str(e)) from e
        return {
            "request_id": request_id,
            "model": result["model"],
            "task": result["task"],
            "status": "completed",
            "output": _tensor_meta(result["output"]),
            "metadata": result["metadata"],
            "provenance": result.get("provenance"),
            "duration_seconds": round(time.perf_counter() - started, 4),
        }

    return app


def _model_json(m: ModelManifest, runtime: BrainRuntime) -> dict[str, Any]:
    return {
        "id": m.id,
        "name": m.name,
        "version": m.version,
        "modalities": m.modalities,
        "capabilities": m.capabilities,
        "license": m.license.model_dump(),
        "status": m.status,
        "installed": runtime.manager.is_installed(m.id),
    }
