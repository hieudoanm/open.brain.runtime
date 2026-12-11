import type { Metadata } from 'next';
import type { FC } from 'react';
import Link from 'next/link';
import { PiTerminal } from 'react-icons/pi';

import CliBlock from '@/components/CliBlock';

export const metadata: Metadata = {
  title: 'Downloads',
  description:
    'Install obr from the GitHub release assets with uv — source tarball or wheel. Extras add Hugging Face downloads, torch inference and the REST server.',
  alternates: { canonical: '/downloads/' },
};

const GITHUB = 'https://github.com/hieudoanm/open.brain.runtime';
const RELEASE = `${GITHUB}/releases/latest`;
const TARBALL = `${GITHUB}/releases/download/latest/open_brain_runtime.tar.gz`;
const WHEEL = `${GITHUB}/releases/download/latest/open_brain_runtime-0.0.1-py3-none-any.whl`;

const AGENT_PROMPT = `Set up obr so I can run multiple brain foundation models.

obr is the Ollama equivalent for EEG, MEG, iEEG, fMRI and fNIRS foundation models. It runs open models locally on this computer.

Before you do anything, read the docs: https://hieudoanm.github.io/open.brain.runtime/docs/

Then:
1. If the obr command is not installed, install it. On macOS or Linux, run: uv tool install 'open-brain-runtime[hf,models] @ ${TARBALL}'.
2. Ask me what brain data I want to encode and which model to use (obr search lists the registry).
3. Pull the model with: obr pull <model-id>
4. Run inference with: obr run <model-id> -i <recording> -m <modality>`;

const Downloads: FC = () => (
  <main className="mx-auto w-full max-w-6xl px-5 pt-20 pb-16">
    <h1 className="text-base-content m-0 text-3xl leading-tight font-bold tracking-tight text-balance md:text-5xl">
      Download obr
    </h1>
    <p className="text-base-content/60 mt-4 text-lg">
      Get started by installing obr — Python 3.12+, from the GitHub release
      assets.
    </p>

    <section className="mt-12">
      <h2 className="text-base-content m-0 mb-6 flex items-center gap-2 text-xl font-bold">
        <PiTerminal className="h-5 w-5" /> Install
      </h2>
      <div className="space-y-8">
        <div>
          <h3 className="text-base-content/80 m-0 mb-3 text-sm font-semibold">
            uv{' '}
            <span className="text-base-content/40 font-normal">
              (recommended — source tarball)
            </span>
          </h3>
          <CliBlock
            label="terminal"
            lines={[`$ uv tool install 'open-brain-runtime[hf,models] @ ${TARBALL}'`]}
          />
        </div>
        <div>
          <h3 className="text-base-content/80 m-0 mb-3 text-sm font-semibold">
            uv <span className="text-base-content/40 font-normal">(wheel)</span>
          </h3>
          <CliBlock
            label="terminal"
            lines={[`$ uv tool install 'open-brain-runtime[hf,models] @ ${WHEEL}'`]}
          />
        </div>
        <div>
          <h3 className="text-base-content/80 m-0 mb-3 text-sm font-semibold">
            From source
          </h3>
          <CliBlock
            label="terminal"
            lines={[
              '$ git clone https://github.com/hieudoanm/open.brain.runtime.git',
              '$ cd open.brain.runtime/packages/python && uv sync --extra dev',
            ]}
          />
        </div>
      </div>
      <p className="text-base-content/50 mt-6 mb-0 text-sm">
        Extras:{' '}
        <code>[hf]</code> Hugging Face downloads · <code>[models]</code> torch +
        MNE for FIF/EDF inputs and inference · <code>[serve]</code> REST API ·{' '}
        <code>[braindecode]</code> the five braindecode-family adapters ·{' '}
        <code>[universal-brain]</code> the Meta adapter.{' '}
        <a
          href={RELEASE}
          target="_blank"
          rel="noreferrer"
          className="link link-primary">
          Release assets ↗
        </a>
      </p>
    </section>

    <section className="mt-14">
      <h2 className="text-base-content m-0 mb-6 text-xl font-bold">
        Serve
      </h2>
      <CliBlock
        label="terminal"
        lines={['$ obr serve --port 11435', '# binds 127.0.0.1 only']}
      />
      <p className="text-base-content/60 mt-4 mb-0 text-sm leading-relaxed">
        Local REST API: <code>/api/models</code>, <code>/api/encode</code>,
        load/unload. Python client:{' '}
        <code>from open_brain_runtime.sdk import BrainClient</code>. In-process
        SDK:{' '}
        <code>from open_brain_runtime import BrainRuntime</code>.
      </p>
    </section>

    <section className="mt-14">
      <h2 className="text-base-content m-0 mb-2 text-xl font-bold">
        Building with an agent?
      </h2>
      <p className="text-base-content/60 mt-0 mb-4 text-sm">
        Paste this prompt into your coding agent to set up obr.
      </p>
      <CliBlock label="prompt" lines={AGENT_PROMPT.split('\n')} />
    </section>

    <div className="mt-14 flex flex-wrap gap-3">
      <Link href="/docs/" className="btn btn-primary btn-sm">
        Read the docs
      </Link>
      <a
        href={GITHUB}
        target="_blank"
        rel="noreferrer"
        className="btn btn-outline btn-sm">
        GitHub
      </a>
    </div>
  </main>
);

export default Downloads;
