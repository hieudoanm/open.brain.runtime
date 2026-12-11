# Universal Brain — EEG / MEG / iEEG / fMRI / fNIRS

Universal Brain (facebookresearch) is the flagship multimodal encoder —
one checkpoint covering five modalities. **85M params, 768-d tokens**,
weights CC-BY-NC-4.0 (non-commercial).

This adapter is different: it delegates to the official `universal-brain`
package, which does its own preprocessing. Input is always a **file path**
— in-memory arrays are rejected.

Checkpoint: `facebook/universal-brain-base` (~509 MB).

## Install

```bash
uv tool install 'open-brain-runtime[hf,models,universal-brain] @ https://github.com/hieudoanm/open.brain.runtime/releases/download/latest/open_brain_runtime.tar.gz'
obr pull universal-brain
```

## Input requirements

- MNE-compatible files (`.fif`, `.edf`, `.bdf`, `.vhdr`, `.snirf`) for
  electrophysiology; fMRI/fNIRS need their respective formats (CIFTI,
  SNIRF — the fMRI/fNIRS paths are declared but **untested**)
- Windows: **8 s** for EEG/MEG/iEEG, **16 s** for fMRI/fNIRS
- The upstream 0.1 Hz EEG highpass needs **>~35 s** of continuous data —
  short recordings fail inside upstream preprocessing
- Modality is auto-detected from channel types; override with `-m`

## Run — EEG

```bash
git clone https://github.com/mne-tools/mne-python.git /tmp/mne  # or any .fif
obr run universal-brain -i test_raw.fif -m eeg
```

## Run — MEG / iEEG

Same command, different file and modality:

```bash
obr run universal-brain -i test_meg_raw.fif -m meg
obr run universal-brain -i ieeg.edf -m ieeg
```

## Expected output

Tokens per window: `(windows, channels × patches, 768)`:

```
# verified shapes on MPS:
# EEG  (1, 512, 768)   MEG  (1, 640, 768)   iEEG  (1, 320, 768)
```

## Gotchas

- **File path only** — `BrainRecording.data` arrays are rejected by design;
  upstream reads the file itself.
- fNIRS requires SNIRF/NIRX/Hitachi input (MNE can write `.snirf`); fMRI
  requires CIFTI — neither has been verified end-to-end.
- Non-commercial weights — check `license.weights` before redistribution.
