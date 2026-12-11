# Changelog

## 0.0.1

- Initial scaffold: registry, model lifecycle, CLI, data layer, Universal Brain adapter.
- Provenance: SHA-256 checkpoint hashes at pull time, full execution record per encode.
- REST API (`obr serve`) + `BrainClient` SDK; verified end-to-end with real inference.
- Verified real inference on EEG, MEG, iEEG; fNIRS (SNIRF) and fMRI (CIFTI) untested.
- `universal-brain` upstream pinned to v0.1.1 via the `universal-brain` extra.
- Second adapter: BIOT (braindecode, EEG, 18ch @200 Hz) — proves the adapter
  abstraction handles a different architecture and dep set. Verified live.
- `obr run --channels` for explicit channel-subset selection.
- Four more braindecode adapters, all verified with real inference:
  CBraMod (eeg), BENDR (eeg), BrainBERT (ieeg), Brant (ieeg).
- Shared EEG/iEEG ingestion pipeline (`adapters/_shared.py` +
  `braindecode_base.py`) used by all braindecode adapters.
- Three more adapters, all verified with real inference:
  LaBraM (eeg, channel-name montage), BrainOmni (eeg, custom adapter),
  BrainLM (fmri, A424-parcellated timeseries; vendored `brainlm_mae`
  modelling code under `vendor/`, transformers>=5 compat patches).
- BrainLM input is a `(424, n_timepoints)` `.npy` of normalized BOLD —
  CIFTI/NIfTI/BIDS ingestion is not implemented yet.
- BrainFM (3D MRI volumes) and POYO (spike times + behaviour) assessed and
  deferred: both need input formats the data layer does not ingest
  (NIfTI/MGZ volumes; NWB spike times), and POYO is a behaviour decoder
  rather than an embedding encoder.
- Brain-OF adapter (eeg/meg/fmri): vendored `models/`+`datasets/transform`
  subset from HanningGuo/BrainOF (Apache-2.0), Base checkpoint 47.5M params.
  Any-resolution input — no fixed channel count; 2048-token windowing.
  Verified on EEG, MEG and fMRI inputs.
- Two position-aware EEG adapters, verified with real inference:
  REVE (braindecode port, 200 Hz, electrode (x,y,z)+time 4-D positional
  encoding, arbitrary montages; weights REVE Responsible Use License) and
  LUNA (braindecode port, 256 Hz, topology-agnostic query latent, ~7M
  params; weights CC BY-ND 4.0). New `PositionEegAdapter` base resolves
  per-recording electrode positions from the MNE header — MNE files only,
  `.npy` rejected. `Artifact.filename` now maps to `allow_patterns` in
  the downloader (LUNA pulls only `LUNA_base.safetensors` + config).
