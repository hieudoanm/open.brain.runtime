# 02 — Features

User-visible behaviour, grouped by surface.

## CLI (`obr`)

| Command             | Behaviour                                                        |
| ------------------- | ---------------------------------------------------------------- |
| `obr version`       | Print `open-brain-runtime <version>`                             |
| `obr search [q]`    | Rich table (name, version, modalities, capabilities, status, licence) or `--json`; query matches id/name/description/modality |
| `obr pull <id>`     | Download all manifest artifacts into `~/.open-brain/models/<id>/checkpoints/`; writes `manifest.yaml`, `metadata.json` (incl. checkpoint SHA-256); refuses if already installed |
| `obr list`          | Installed models with size; `--json`                              |
| `obr show <id>`     | Manifest summary: version, provider, modalities, capabilities, status, licences, devices, installed flag |
| `obr inspect <id>`  | Loads the model and prints adapter `get_info()` (requires install + deps) |
| `obr run <id>`      | `-i/--input` recording (`.fif .edf .bdf .vhdr .snirf .nir .hdr .npy .npz`), `-m/--modality`, `-t/--task` (only `encode`), `-d/--device`, `-c/--channels` comma list, `--json` |
| `obr ps`            | Models currently loaded (shared state file — CLI and server see the same) |
| `obr rm <id>`       | Delete install dir; prompts unless `-y/--yes`                    |
| `obr serve`         | `--host` (default `127.0.0.1`), `--port` (default `11435`); needs `[serve]` extra |

Errors print `error: <msg>` to stderr and exit 1; usage errors exit 2
(typer default). Every registry-facing command supports `--json`.

## REST API (`obr serve`)

See [`06-api-specification.md`](06-api-specification.md) — `/api/version`,
`/api/health`, `/api/models`, `/api/models/{id}`, `/api/models/{id}/load`,
`/api/models/{id}/unload`, `/api/encode`. `OpenBrainError` → HTTP 400;
missing model → 404; bad request body → 422.

## Python SDK

- `BrainRuntime(config=None)` — in-process: `list_models()`, `get_model()`,
  `device_info()`, `load(id, device)`, `unload(id)`, `loaded_ids()`;
  `ModelHandle.encode(recording, **kwargs)` returns
  `{model, model_version, task, output, metadata, provenance}`.
- `BrainClient(base_url)` — httpx wrapper for the REST API; `encode()`
  returns metadata + output shape/dtype (raw tensors stay server-side).

## Model adapters (v0.1)

| id               | Family          | Modalities                    | Notes                                   |
| ---------------- | --------------- | ----------------------------- | --------------------------------------- |
| `universal-brain`| Meta UB base    | eeg, meg, ieeg, fnirs, fmri   | own adapter, needs `universal-brain` extra |
| `bendr`          | braindecode     | eeg                           | 20 ch, 250 Hz, 4 s windows, min-max scale |
| `biot`           | braindecode     | eeg                           | 18 ch, 200 Hz, 5 s windows, p95 scale   |
| `brainbert`      | braindecode     | eeg                           | shared `BraindecodeEegAdapter` pipeline |
| `brant`          | braindecode     | eeg                           | same pipeline                            |
| `cbramod`        | braindecode     | eeg                           | same pipeline                            |

All adapters require the `braindecode` extra except `universal-brain`,
which needs its own extra. All manifests are `status: experimental`.
