All runtime errors derive from `OpenBrainError`. The CLI prints
`error: <message>` to stderr; the REST API maps them to HTTP 400.

## Exception types

| Exception | Meaning |
| --------- | ------- |
| `OpenBrainError` | Base class for all runtime errors |
| `ModelNotFoundError` | Model id not in the registry — `obr search` lists valid ids |
| `ModelNotInstalledError` | Known but not pulled — run `obr pull <id>` |
| `AlreadyInstalledError` | `obr pull` on an installed model — `obr rm` first |
| `DownloadError` | Checkpoint download failed (network, HF auth, …) |
| `IntegrityError` | Downloaded artifact failed SHA-256 verification |
| `DeviceError` | Requested device unavailable |
| `ModelDependencyError` | Missing optional dependency — the message names the extra to install (e.g. `[braindecode]`, `[serve]`) |
| `ValidationError` | Bad modality, channel name, input shape, sampling rate, file format or unsupported device — never silently worked around |
| `NotLoadedError` | `unload`/`encode`/`get_loaded` on a model that isn't loaded — `load()` first |
| `UnsupportedCapabilityError` | Task not in the manifest's `capabilities` (v0.1: only `encode` exists) |

## Exit codes (CLI)

| Code | Meaning |
| ---- | ------- |
| 0 | Success (including declined confirmations) |
| 1 | Runtime error — `OpenBrainError` on stderr |
| 2 | Usage error — bad flags/arguments (typer) |

## HTTP mapping (REST)

- `OpenBrainError` → **400** `{error: "…"}`
- Unknown model id → **404**
- Missing `input.path` / invalid body → **422**

The Python SDK's `BrainClient` surfaces these as `httpx.HTTPStatusError` via
`raise_for_status()`.

## Troubleshooting

| Symptom | Fix |
| ------- | --- |
| `ModelDependencyError` on run/inspect | Install the extra named in the message — e.g. `uv tool install 'open-brain-runtime[models,braindecode] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'` |
| `requires the 'serve' extra` | `uv tool install 'open-brain-runtime[serve] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'` before `obr serve` |
| Unsupported file format | Check the extension — see [formats](/docs/formats/) |
| Modality not supported | Pass `-m` to override, or check the manifest's modalities on `obr show <id>` |
| Channel errors | Names must match the recording exactly — list them via MNE or pass `-c` with the right subset |
| Out of disk / slow pull | Weights land in `~/.open-brain/models/` — set `OPEN_BRAIN_HOME` to relocate; HF cache via `HF_HOME` |
| Gated HF repo | `huggingface-cli login` or set `HF_TOKEN` |
