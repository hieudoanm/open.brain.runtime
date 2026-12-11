From zero to a local brain-signal embedding in three commands. You need
Python ≥ 3.12 and a recording file (`.fif`, `.edf`, `.npy`, … — see
[recording formats](/docs/formats/)).

## Install

The recommended install pulls the Hugging Face downloader, the torch/MNE
inference stack and the braindecode-family adapter support in one shot:

```bash
uv tool install 'open-brain-runtime[hf,models,braindecode] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
```

With pip instead: `pip install 'open-brain-runtime[hf,models,braindecode] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'`.
Prefer minimal? The base package alone gives you the CLI and registry — add
extras as needed (`hf`, `models`, `braindecode`, `universal-brain`,
`brainof`, `brainlm`, `serve`, `sdk`). Full table on the
[downloads page](/downloads/).

## First run

```bash
# 1. see what's in the registry
obr search

# 2. download a model (~/.open-brain/models/)
obr pull biot

# 3. encode a recording
obr run biot -i recording.fif -m eeg -c Fp1,Fp2,Fpz
```

Expected output — the resolved device, output shape and dtype:

```
encoded biot with eeg
  device: cpu
  shape:  [1, 8, 160]
  dtype:  float32
```

Every encode also returns a [provenance](/docs/provenance/) record. Use
`--json` on any command for machine-readable output, and `obr ps` to see
what's currently loaded.

## Next steps

- Pick an interface: [CLI](/docs/cli/), [Python SDK](/docs/sdk/) or
  [REST API](/docs/api/).
- Browse the [model catalog](/models/) — twelve foundation models across EEG,
  MEG, iEEG, fMRI and fNIRS.
- Serving others? `obr serve` starts a local REST API on
  `127.0.0.1:11435`.
