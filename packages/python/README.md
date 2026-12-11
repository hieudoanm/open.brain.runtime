# Open Brain Runtime (`obr`)

Run brain foundation models locally — the Ollama experience for EEG, MEG, iEEG,
fMRI and fNIRS foundation models.

## Install

```bash
uv tool install 'open-brain-runtime @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'   # or: uv sync in this repo
```

Optional extras:

```bash
uv tool install 'open-brain-runtime[hf] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'     # model downloads from Hugging Face
uv tool install 'open-brain-runtime[models] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz' # torch + MNE for FIF/EDF inputs and inference
```

## Usage

```bash
obr search                  # list models in the registry
obr pull universal-brain    # download checkpoint (~/.open-brain/models/)
obr list                    # installed models
obr show universal-brain    # manifest metadata
obr inspect universal-brain # adapter info
obr run universal-brain --input recording.fif --modality eeg --task encode
obr ps                      # loaded models
obr rm universal-brain
```

Python SDK:

```python
from open_brain_runtime import BrainRuntime

runtime = BrainRuntime()
model = runtime.load("universal-brain")
result = model.encode(recording)  # recording: BrainRecording from data.formats
print(result["output"]["shape"])
runtime.unload("universal-brain")
```

## REST API

```bash
uv tool install 'open-brain-runtime[serve] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
obr serve --port 11435   # binds 127.0.0.1 only
```

Endpoints: `GET /api/version|health|models|models/{id}`, `POST /api/models/{id}/load|unload`,
`POST /api/encode`. Python client: `uv add 'open-brain-runtime[sdk] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'`, then
`from open_brain_runtime.sdk import BrainClient`.

## Models

| Model | Modalities | Capabilities | Notes |
| ----- | ---------- | ------------ | ----- |
| `universal-brain` | eeg, meg, ieeg, fnirs, fmri | encode | Meta encoder; needs `universal-brain` extra; fNIRS/fMRI untested |
| `biot` | eeg | encode | braindecode port; 18ch @200 Hz, 5 s windows |
| `cbramod` | eeg | encode | braindecode port; 19ch @200 Hz, 30 s windows |
| `bendr` | eeg | encode | braindecode port; 20ch @250 Hz, 4 s windows |
| `brainbert` | ieeg | encode | braindecode port; 2048 Hz, 1 s windows, any channel count |
| `brant` | ieeg | encode | braindecode port; 16ch @250 Hz, 90 s windows, ~508M params |
| `labram` | eeg | encode | braindecode port; 200 Hz, channel-name matching, 1 s patches |
| `brainomni` | eeg | encode | MIT; 256 Hz, 19-ch default montage |
| `brainlm` | fmri | encode | ViT-MAE on A424 parcels; 200-TR windows; needs `brainlm` extra |
| `brainof` | eeg, meg, fmri | encode | Brain-OF (NeurIPS 2026); any channel count, 256-d embeddings; needs `brainof` extra |
| `reve` | eeg | encode | 4-D electrode-position encoding, arbitrary montages; 200 Hz; REVE Responsible Use weights |
| `luna` | eeg | encode | topology-agnostic latent queries, linear in channels; 256 Hz; CC BY-ND weights |

All braindecode models need the `braindecode` extra. EEG models accept
`--channels name1,name2,...` when the recording's channel count differs from
the checkpoint's. `reve` and `luna` additionally need an MNE file — they
read electrode positions from the header (`.npy` input is rejected).

## Verified

Real inference confirmed on EEG, MEG and iEEG with Universal Brain, and EEG
with BIOT, CBraMod, BENDR, LaBraM and BrainOmni, iEEG with BrainBERT and
Brant, and fMRI (parcellated A424 timeseries) with BrainLM — all on MPS.
Universal Brain fNIRS (SNIRF) and fMRI (CIFTI) remain untested.

## Status

v0.1: registry, model lifecycle, CLI, data layer, REST API, SDK, and the
Universal Brain adapter. Second model adapter is planned.

## License

MIT for this code. Model weights keep their own licences (e.g. Universal Brain
weights are CC BY-NC 4.0 — non-commercial use only).
