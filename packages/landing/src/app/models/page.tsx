import type { Metadata } from 'next';
import type { FC } from 'react';

import ModelsBrowser from './ModelsBrowser';
import type { ModelEntry } from './ModelsBrowser';

export const metadata: Metadata = {
  title: 'Models',
  description:
    'Model library for obr — Universal Brain plus foundation models across EEG, MEG, iEEG, fMRI and fNIRS.',
  alternates: { canonical: '/models/' },
};

const MODELS: ModelEntry[] = [
  {
    id: 'universal-brain',
    name: 'Universal Brain',
    provider: 'facebookresearch',
    description:
      'Meta foundation model jointly trained on EEG, MEG, iEEG, fMRI and fNIRS. Base encoder, 12 layers, width 768.',
    modalities: ['eeg', 'meg', 'ieeg', 'fmri', 'fnirs'],
    tags: ['eeg meg ieeg fmri fnirs', '85M params', 'encode'],
    specs: ['85M params', 'cpu · mps · cuda'],
    upstream: 'https://huggingface.co/facebook/universal-brain-base',
  },
  {
    id: 'brainof',
    name: 'Brain-OF',
    provider: 'han-ning',
    description:
      'Brain-OF (Guo et al., NeurIPS 2026): omnifunctional foundation model jointly pretrained on fMRI, EEG and MEG (37 datasets, 5.87M samples). Any-resolution ARNESS sampler — no fixed channel count; 256-d embeddings.',
    modalities: ['eeg', 'meg', 'fmri'],
    tags: ['eeg meg fmri', '47.5M params', 'any channels', '256-d', 'encode'],
    specs: ['47.5M params', 'cpu · mps · cuda'],
    upstream: 'https://huggingface.co/han-ning/Brain-OF-Base',
  },
  {
    id: 'biot',
    name: 'BIOT',
    provider: 'braindecode',
    description:
      'Biosignal Transformer (Yang et al. 2023): channel-as-token linear Transformer pretrained on six EEG datasets.',
    modalities: ['eeg'],
    tags: ['eeg', '18ch @200Hz', '5s windows', 'encode'],
    specs: ['3.4M params'],
    upstream: 'https://huggingface.co/braindecode/biot-pretrained-six-datasets-18chs',
  },
  {
    id: 'cbramod',
    name: 'CBraMod',
    provider: 'braindecode',
    description:
      'Criss-Cross Brain Foundation Model for EEG decoding (Wang et al. 2024), pretrained on TUEG (>9,000 h).',
    modalities: ['eeg'],
    tags: ['eeg', '19ch @200Hz', '30s windows', 'encode'],
    specs: ['4.9M params'],
    upstream: 'https://huggingface.co/braindecode/cbramod-pretrained',
  },
  {
    id: 'bendr',
    name: 'BENDR',
    provider: 'braindecode',
    description:
      'Benchmark EEG Transformer for self-supervised learning (Kostas et al. 2021), pretrained on the TUH EEG Corpus.',
    modalities: ['eeg'],
    tags: ['eeg', '20ch @250Hz', '4s windows', 'encode'],
    specs: [],
    upstream: 'https://huggingface.co/braindecode/braindecode-bendr',
  },
  {
    id: 'labram',
    name: 'LaBraM',
    provider: 'braindecode',
    description:
      'Large Brain Model for EEG (Jiang et al. 2024, ICLR): VQ-token masked prediction pretrained on ~2,500 h from ~20 datasets.',
    modalities: ['eeg'],
    tags: ['eeg', '200Hz', '1s patches', '≤128 ch', 'encode'],
    specs: ['5.8M params'],
    upstream: 'https://huggingface.co/braindecode/labram-pretrained',
  },
  {
    id: 'brainomni',
    name: 'BrainOmni',
    provider: 'OpenTSLab',
    description:
      'Brain foundation model for unified EEG and MEG signals (Xiao et al. 2025, NeurIPS): frozen BrainTokenizer + criss-cross attention. EEG only in v0.1.',
    modalities: ['eeg'],
    tags: ['eeg', '256Hz', '2s windows', 'montage-adaptive', 'encode'],
    specs: [],
    upstream: 'https://huggingface.co/braindecode/brainomni-base-pretrained',
  },
  {
    id: 'brainbert',
    name: 'BrainBERT',
    provider: 'braindecode',
    description:
      'Self-supervised foundation model for intracranial signals (Wang et al. 2023): masked spectrogram modelling over per-channel STFTs. sEEG/ECoG.',
    modalities: ['ieeg'],
    tags: ['ieeg', '2048Hz', '1s windows', 'any channels', 'encode'],
    specs: [],
    upstream: 'https://huggingface.co/braindecode/brainbert-pretrained',
  },
  {
    id: 'brant',
    name: 'Brant',
    provider: 'braindecode',
    description:
      'Foundation model for intracranial neural signals (Zhang et al. 2023, NeurIPS): temporal + spatial transformers over iEEG patches, pretrained on ~1 TB of sEEG.',
    modalities: ['ieeg'],
    tags: ['ieeg', '16ch @250Hz', '90s windows', 'encode'],
    specs: ['508M params'],
    upstream: 'https://huggingface.co/braindecode/brant-pretrained',
  },
  {
    id: 'brainlm',
    name: 'BrainLM',
    provider: 'vandijklab',
    description:
      'Brain Language Model (van Dijk Lab, Yale; ICLR 2024): ViT-MAE pretrained on 6,700 h of parcellated fMRI (UK Biobank + HCP).',
    modalities: ['fmri'],
    tags: ['fmri', 'A424 parcels', '200-TR windows', 'encode'],
    specs: ['111M params'],
    upstream: 'https://huggingface.co/vandijklab/brainlm',
  },
  {
    id: 'reve',
    name: 'REVE',
    provider: 'brain-bzh',
    description:
      'Representation for EEG with Versatile Embeddings (El Ouahidi et al. 2025): 4-D positional encoding over electrode (x,y,z) + time — arbitrary montages, pretrained on 60,000+ h / 92 datasets.',
    modalities: ['eeg'],
    tags: ['eeg', '200Hz', 'any montage', 'electrode positions', 'encode'],
    specs: ['69M params'],
    upstream: 'https://huggingface.co/brain-bzh/reve-base',
  },
  {
    id: 'luna',
    name: 'LUNA',
    provider: 'pulp-bio',
    description:
      'Latent Unified Network Architecture (Döner et al., NeurIPS 2025): topology-agnostic EEG — learned queries compress any montage into a fixed latent; compute scales linearly with channels. TUEG + Siena, >21,000 h.',
    modalities: ['eeg'],
    tags: ['eeg', '256Hz', 'any montage', 'linear in channels', 'encode'],
    specs: ['7M params (base)'],
    upstream: 'https://huggingface.co/PulpBio/LUNA',
  },
];

const Models: FC = () => (
  <main className="mx-auto w-full max-w-6xl px-5 pt-20 pb-16">
    <h1 className="text-base-content m-0 mb-8 text-3xl leading-tight font-bold tracking-tight text-balance md:text-4xl">
      Models
    </h1>
    <ModelsBrowser models={MODELS} />
  </main>
);

export default Models;
