# Examples

Runnable Jupyter notebooks — one per model supported by
[`open-brain-runtime`](../packages/python). Each notebook generates its own
synthetic input, loads the model through `BrainRuntime` (the same code path
as `obr run`) and prints the embedding shape/dtype plus provenance.

## Setup

```bash
cd examples
uv sync
```

This installs the runtime from `../packages/python` with all model extras
(hf, models, braindecode, universal-brain, brainof, brainlm) plus Jupyter.

Pull the checkpoints first (one-time, ~13 GB total into
`~/.open-brain/models/`):

```bash
for m in universal-brain brainof brainomni labram cbramod biot bendr \
         brainbert brant brainlm reve luna; do
  uv run obr pull "$m"
done
```

## Run

```bash
uv run jupyter lab            # interactive
```

Re-execute every notebook headlessly:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace *.ipynb
```

## Notebooks

`all.ipynb` encodes the same EEG recording with every EEG-capable model
and compares shapes plus cross-model cosine similarity. The per-model
notebooks live in `models/`.

| Notebook                       | Model                                 | Input                       | Expected output              |
| ------------------------------ | ------------------------------------- | --------------------------- | ---------------------------- |
| `models/universal-brain.ipynb` | EEG/MEG/iEEG/fMRI/fNIRS encoder (85M) | synthetic EEG `.fif`        | `(windows, ch×patches, 768)` |
| `models/brainof.ipynb`         | Brain-OF, any channel count (47.5M)   | synthetic EEG `.fif`        | `(windows, 256)`             |
| `models/brainomni.ipynb`       | EEG, montage-adaptive                 | synthetic EEG `.fif`        | `(windows, 8192)`            |
| `models/labram.ipynb`          | EEG, canonical 10-10 names            | synthetic EEG `.fif`        | `(windows, 200)`             |
| `models/cbramod.ipynb`         | EEG, 19 ch / 30 s windows             | synthetic EEG `.fif`        | `(windows, 200)`             |
| `models/biot.ipynb`            | EEG, 18 ch / 5 s windows              | synthetic EEG `.fif`        | `(windows, 256)`             |
| `models/bendr.ipynb`           | EEG, 20 ch / 4 s windows              | synthetic EEG `.fif`        | `(windows, 512)`             |
| `models/brainbert.ipynb`       | iEEG, any channels                    | synthetic sEEG `.fif`       | `(windows, 768)`             |
| `models/brant.ipynb`           | iEEG, 16 ch / 90 s windows            | synthetic sEEG `.fif`       | `(windows, 2048)`            |
| `models/brainlm.ipynb`         | fMRI, A424 parcels                    | synthetic `(424, T)` `.npy` | `(windows, 768)`             |
| `models/reve.ipynb`            | EEG, electrode positions              | synthetic EEG `.fif`        | `(1, ch, patches, 512)`      |
| `models/luna.ipynb`            | EEG, topology-agnostic                | synthetic EEG `.fif`        | `(1, patches, 256)`          |

Generated inputs land in `data/` (or `models/data/` for the per-model notebooks) (gitignored). Swap the path for a
real recording — see `../packages/landing/docs/examples/<model>.md` for each
model's input contract.
