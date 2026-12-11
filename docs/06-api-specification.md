# 06 — API specification

## CLI

`obr [--help]` — typer app; global flags are per-command `--json` where
noted. Exit codes: 0 ok, 1 runtime `OpenBrainError`, 2 usage.

| Command | Arguments / options |
| ------- | ------------------- |
| `version` | — |
| `search` | `[query]`, `--json` |
| `pull` | `<model>` |
| `list` | `--json` |
| `show` | `<model>`, `--json` |
| `inspect` | `<model>`, `--json` (loads model — needs install + extras) |
| `ps` | `--json` |
| `rm` | `<model>`, `-y/--yes` |
| `run` | `<model>`, `-i/--input PATH` (required), `-m/--modality`, `-t/--task encode`, `-d/--device cpu|mps|cuda|auto`, `-c/--channels a,b,c`, `--json` |
| `serve` | `--host` (default `127.0.0.1`), `--port` (default `11435`) |

`--json` outputs are machine-readable dumps of the same objects the tables
show (manifest `model_dump`, installed list, adapter `get_info()`, encode
`{model, task, metadata{shape,dtype}}`).

## REST API — `obr serve` (FastAPI, `create_app()`)

Base: `http://127.0.0.1:11435`. Errors: `OpenBrainError` → 400
`{"error": msg}`; unknown model → 404; invalid body → 422.

| Method & path                          | Body / params                                   | Returns |
| -------------------------------------- | ----------------------------------------------- | ------- |
| `GET /api/version`                     | —                                               | `{version}` |
| `GET /api/health`                      | —                                               | `{status, loaded[]}` |
| `GET /api/models`                      | —                                               | manifest summaries + `installed` flag |
| `GET /api/models/{id}`                 | —                                               | one manifest summary; 404 if unknown |
| `POST /api/models/{id}/load`           | `?device=auto`                                  | `{model, device}` |
| `POST /api/models/{id}/unload`         | —                                               | `{model, status}` |
| `POST /api/encode`                     | `{model, input:{path, format?}, modality?, task:"encode", device, params{}}` | `{request_id, model, task, status, output:{shape,dtype}, metadata, provenance, duration_seconds}` |

`input.path` is a server-local recording path; `params` forwards kwargs to
the adapter (e.g. `channels`).

## Python SDK

```python
from open_brain_runtime import BrainRuntime
from open_brain_runtime.sdk import BrainClient   # requires [sdk] extra (httpx)

# in-process — full tensor output
runtime = BrainRuntime()
handle = runtime.load("biot", device="auto")
result = handle.encode(recording)               # recording: BrainRecording
runtime.unload("biot")

# remote — metadata only
with BrainClient("http://127.0.0.1:11435") as c:
    c.health(); c.list_models(); c.load("biot")
    out = c.encode("biot", "rec.fif", modality="eeg", channels=["Fp1","Fp2"])
```
