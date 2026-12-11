# Open Brain Runtime (`obr`)

Run brain foundation models locally — the Ollama experience for EEG, MEG, iEEG,
fMRI and fNIRS foundation models.

## Repository layout

| Path               | What it is                                                   |
| ------------------ | ------------------------------------------------------------ |
| `packages/python`  | `open-brain-runtime` Python package + `obr` CLI (uv project) |
| `packages/landing` | Next.js 16 static-export site → GitHub Pages                 |

## Install the CLI

```bash
uv tool install 'open-brain-runtime @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'   # or: cd packages/python && uv sync
```

Optional extras: `[hf]` (Hugging Face downloads), `[models]` (torch + MNE for
FIF/EDF inputs and inference), `[serve]` (REST API).

```bash
obr search                  # list models in the registry
obr pull universal-brain    # download checkpoint (~/.open-brain/models/)
obr run universal-brain --input recording.fif --modality eeg --task encode
obr serve --port 11435      # local REST API (127.0.0.1 only)
```

## Development

```bash
cd packages/python
uv sync --extra dev
uv run pytest
uv run ruff check .

pnpm install   # JS workspace at repo root (packages/landing)
pnpm --filter @open.brain.runtime/landing run typecheck
pnpm --filter @open.brain.runtime/landing run lint
pnpm --filter @open.brain.runtime/landing run build   # static export → out/
```

## License

MIT for the code. Model weights keep their own licences — Universal Brain
weights are CC BY-NC 4.0 (non-commercial use only).
