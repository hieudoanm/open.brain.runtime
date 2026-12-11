"""obr — Open Brain Runtime CLI."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from open_brain_runtime import __version__
from open_brain_runtime.core.config import Config
from open_brain_runtime.core.exceptions import OpenBrainError
from open_brain_runtime.core.model_manager import ModelManager
from open_brain_runtime.core.registry import Registry
from open_brain_runtime.core.runtime import BrainRuntime
from open_brain_runtime.data.formats import load_recording

app = typer.Typer(
    name="obr",
    help="Run brain foundation models locally.",
    no_args_is_help=True,
)
console = Console()
err_console = Console(stderr=True)


def _manager() -> ModelManager:
    return ModelManager(Config())


def _runtime() -> BrainRuntime:
    return BrainRuntime(Config())


def _fail(e: OpenBrainError) -> None:
    err_console.print(f"[red]error:[/red] {e}")
    raise typer.Exit(code=1)


@app.callback()
def main() -> None:
    """Open Brain Runtime."""


@app.command()
def version() -> None:
    """Show runtime version."""
    console.print(f"open-brain-runtime {__version__}")


@app.command()
def search(
    query: str | None = typer.Argument(None, help="Filter by name, id or modality"),
    json_out: bool = typer.Option(False, "--json", help="Machine-readable output"),
) -> None:
    """Search available models in the registry."""
    results = Registry().search(query)
    if json_out:
        console.print_json(json.dumps([m.model_dump(mode="json") for m in results]))
        return
    table = Table("NAME", "VERSION", "MODALITIES", "CAPABILITIES", "STATUS", "LICENSE")
    for m in results:
        table.add_row(
            m.id,
            m.version,
            ",".join(m.modalities),
            ",".join(m.capabilities),
            m.status,
            m.license.weights,
        )
    console.print(table)


@app.command()
def pull(
    model: str = typer.Argument(..., help="Model id, e.g. universal-brain"),
) -> None:
    """Download a model checkpoint."""
    mgr = _manager()
    try:
        installed = mgr.pull(model)
    except OpenBrainError as e:
        _fail(e)
    size_mb = installed.size_bytes / 1e6
    console.print(f"[green]pulled[/green] {model} ({size_mb:.1f} MB) -> {installed.path}")


@app.command(name="list")
def list_models(
    json_out: bool = typer.Option(False, "--json", help="Machine-readable output"),
) -> None:
    """List installed models."""
    installed = _manager().list_installed()
    if json_out:
        console.print_json(
            json.dumps(
                [
                    {
                        "id": m.manifest.id,
                        "version": m.manifest.version,
                        "size_bytes": m.size_bytes,
                    }
                    for m in installed
                ]
            )
        )
        return
    table = Table("NAME", "VERSION", "SIZE", "STATUS")
    for m in installed:
        table.add_row(m.manifest.id, m.manifest.version, _human_size(m.size_bytes), "installed")
    console.print(table if installed else "[dim]no models installed[/dim]")


@app.command()
def show(
    model: str = typer.Argument(..., help="Model id"),
    json_out: bool = typer.Option(False, "--json", help="Machine-readable output"),
) -> None:
    """Show model manifest metadata."""
    manifest = _manager().get_manifest(model)
    if json_out:
        console.print_json(json.dumps(manifest.model_dump(mode="json")))
        return
    console.print(f"[bold]{manifest.name}[/bold] ({manifest.id})")
    console.print(f"  version:      {manifest.version}")
    console.print(f"  provider:     {manifest.provider}")
    console.print(f"  modalities:   {', '.join(manifest.modalities)}")
    console.print(f"  capabilities: {', '.join(manifest.capabilities)}")
    console.print(f"  status:       {manifest.status}")
    console.print(
        f"  license:      code={manifest.license.code} weights={manifest.license.weights}"
    )
    console.print(f"  devices:      {', '.join(manifest.supported_devices)}")
    installed = _manager().is_installed(model)
    console.print(f"  installed:    {'yes' if installed else 'no'}")
    if manifest.description:
        console.print(f"  description:  {manifest.description}")


@app.command()
def inspect(
    model: str = typer.Argument(..., help="Model id"),
    json_out: bool = typer.Option(False, "--json", help="Machine-readable output"),
) -> None:
    """Show detailed model info via its adapter (requires the model installed)."""
    runtime = _runtime()
    try:
        handle = runtime.load(model)
    except OpenBrainError as e:
        _fail(e)
    info = handle.adapter.get_info()
    runtime.unload(model)
    if json_out:
        console.print_json(json.dumps(info))
        return
    console.print_json(json.dumps(info, indent=2))


@app.command()
def ps(
    json_out: bool = typer.Option(False, "--json", help="Machine-readable output"),
) -> None:
    """List currently loaded models."""
    loaded = _manager().loaded_models()
    if json_out:
        console.print_json(json.dumps(loaded))
        return
    table = Table("NAME", "DEVICE")
    for m in loaded:
        table.add_row(m.get("model", "?"), m.get("device", "?"))
    console.print(table if loaded else "[dim]no models loaded[/dim]")


@app.command()
def rm(
    model: str = typer.Argument(..., help="Model id to remove"),
    confirm: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation"),
) -> None:
    """Delete an installed model."""
    mgr = _manager()
    if not mgr.is_installed(model):
        _fail(OpenBrainError(f"Model '{model}' is not installed."))
    if not confirm and not typer.confirm(f"Delete '{model}' and its checkpoints?"):
        raise typer.Exit(code=0)
    try:
        mgr.remove(model)
    except OpenBrainError as e:
        _fail(e)
    console.print(f"[green]removed[/green] {model}")


@app.command()
def run(
    model: str = typer.Argument(..., help="Model id"),
    input_path: Path = typer.Option(..., "--input", "-i", help="Recording file (.fif, .edf, .npy)"),
    modality: str | None = typer.Option(None, "--modality", "-m", help="Override modality"),
    task: str = typer.Option("encode", "--task", "-t", help="Task (only 'encode' in v0.1)"),
    device: str = typer.Option("auto", "--device", "-d", help="cpu | mps | cuda | auto"),
    channels: str | None = typer.Option(
        None, "--channels", "-c", help="Comma-separated channel names to select"
    ),
    json_out: bool = typer.Option(False, "--json", help="Machine-readable output"),
) -> None:
    """Run inference on a recording file."""
    if task != "encode":
        _fail(OpenBrainError(f"Unsupported task '{task}'. Only 'encode' is available in v0.1."))
    try:
        recording = load_recording(input_path, modality=modality)
        handle = _runtime().load(model, device=device)
        kwargs = {}
        if channels:
            kwargs["channels"] = [c.strip() for c in channels.split(",") if c.strip()]
        result = handle.encode(recording, modality=modality, **kwargs)
    except OpenBrainError as e:
        _fail(e)
    output = result["output"]
    shape = output.get("shape") if isinstance(output, dict) else None
    if json_out:
        meta = dict(result["metadata"])
        meta["shape"] = shape
        meta["dtype"] = output.get("dtype") if isinstance(output, dict) else None
        console.print_json(
            json.dumps({"model": result["model"], "task": result["task"], "metadata": meta})
        )
        return
    console.print(f"[green]encoded[/green] {result['model']} with {recording.modality}")
    console.print(f"  device: {result['metadata']['device']}")
    console.print(f"  shape:  {shape}")
    console.print(f"  dtype:  {output.get('dtype') if isinstance(output, dict) else '?'}")


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", help="Bind address (keep local)"),
    port: int = typer.Option(11435, "--port", "-p", help="Port"),
) -> None:
    """Start the local REST API server."""
    try:
        import uvicorn

        from open_brain_runtime.api.app import create_app
    except ImportError:
        _fail(OpenBrainError("Serving requires: pip install 'open-brain-runtime[serve]'"))
    console.print(f"Open Brain Runtime API on http://{host}:{port}")
    uvicorn.run(create_app(), host=host, port=port)


def _human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return f"{n} B"


if __name__ == "__main__":
    app()
