# open-brain-runtime (latest)

Run brain foundation models locally — the Ollama experience for neuroscience. Discover, pull and run open brain models on your own EEG, MEG, iEEG, fMRI and fNIRS recordings.

One runtime behind a CLI (`obr`), a Python SDK (`BrainRuntime` / `BrainClient`) and a local REST API (`obr serve`).

## Install

Not on PyPI yet — install from the release assets on this page. `uv` is the
recommended installer: it puts `obr` in an isolated environment with its own
Python, no venv or system changes needed.

**Source tarball** (stable URL):

```bash
uv tool install 'open-brain-runtime @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
```

**Wheel** (prebuilt, pure Python — filename carries the version):

```bash
uv tool install 'open-brain-runtime @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime-0.0.1-py3-none-any.whl'
```

Or download an asset and install the local file: `uv tool install ./open_brain_runtime.tar.gz`.

Requires Python ≥ 3.12 (`uv` fetches one automatically if needed).

## Optional extras

The base install is lightweight. Add the extras you need at install time:

```bash
# most models (torch + mne + numpy)
uv tool install 'open-brain-runtime[models] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'

# everything: all model backends + REST API + SDK client
uv tool install 'open-brain-runtime[models,braindecode,universal-brain,brainof,brainlm,serve,sdk] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
```

Extras: `models` (torch/mne/numpy), `braindecode` (BIOT, CBraMod, BENDR,
LaBraM, REVE, LUNA), `universal-brain`, `brainof`, `brainlm`, `serve`
(REST API), `sdk` (HTTP client), `hf` (model downloads).

Using `obr` as a library inside a project instead? Add it as a dependency:

```bash
uv add 'open-brain-runtime[models,sdk] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
```

## Supported models (12)

| Model             | Modality                     | Notes                                   |
| ----------------- | ---------------------------- | --------------------------------------- |
| `universal-brain` | EEG, MEG, iEEG (+fNIRS/fMRI) | 85M, file-path input                    |
| `brainof`         | EEG, MEG, fMRI               | any channel count                       |
| `brainomni`       | EEG                          | needs electrode positions               |
| `labram`          | EEG                          | canonical 10-10 names                   |
| `cbramod`         | EEG                          | 19 ch, 30 s windows                     |
| `biot`            | EEG                          | 18 ch, 5 s windows                      |
| `bendr`           | EEG                          | 20 ch, 4 s windows                      |
| `reve`            | EEG                          | electrode positions, arbitrary montages |
| `luna`            | EEG                          | topology-agnostic                       |
| `brainbert`       | iEEG                         | 2048 Hz, any channels                   |
| `brant`           | iEEG                         | 16 ch, 90 s windows                     |
| `brainlm`         | fMRI                         | A424-parcel `.npy` input                |

## Quickstart

```bash
# 1. see what's available
obr search

# 2. pull a model (downloads weights to ~/.open-brain/models/)
obr pull biot

# 3. run it on a recording
obr run biot -i recording.fif --modality eeg

# 4. check what's installed / loaded
obr list
obr ps
```

Input formats: MNE-readable files (`.fif`, `.edf`, `.bdf`, `.vhdr`, `.snirf`)
plus `.npy`/`.npz` for models that accept raw arrays. Every run returns
embeddings plus provenance (device, preprocessing, checkpoint hash).

## REST API

```bash
obr serve            # binds 127.0.0.1:11435
```

Endpoints: `GET /api/models`, `GET /api/models/{id}`, `POST /api/models/{id}/load`,
`POST /api/models/{id}/unload`, `POST /api/encode`, plus `/api/health` and
`/api/version`.

## Python SDK

```python
from open_brain_runtime import BrainRuntime

runtime = BrainRuntime()
handle = runtime.load("biot", device="auto")
result = handle.encode(recording)   # -> embeddings + provenance
```

Remote server: `from open_brain_runtime.sdk import BrainClient` (`[sdk]` extra).

## Verify the install

```bash
obr version    # -> 0.0.1
obr list       # installed models
obr pull biot && obr run biot -i <your-eeg-file>
```

## Notes

- Weights are **not** bundled — `obr pull` downloads them per model.
- Some weights carry their own licences (e.g. REVE Responsible Use, BrainLM
  CC BY-NC-ND); check `obr show <model>` before redistribution.
- Docs: <https://hieudoanm.github.io/open.brain.runtime/docs/>
