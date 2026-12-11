export interface DocsNavItem {
  href: string;
  label: string;
}

export interface DocsNavGroup {
  group: string;
  items: DocsNavItem[];
}

export const DOCS_NAV: DocsNavGroup[] = [
  {
    group: 'Get started',
    items: [
      { href: '/docs/', label: 'Overview' },
      { href: '/docs/quickstart/', label: 'Quickstart' },
    ],
  },
  {
    group: 'Interfaces',
    items: [
      { href: '/docs/cli/', label: 'CLI reference' },
      { href: '/docs/sdk/', label: 'Python SDK' },
      { href: '/docs/api/', label: 'REST API' },
    ],
  },
  {
    group: 'Reference',
    items: [
      { href: '/docs/models/', label: 'Models & adapters' },
      { href: '/docs/formats/', label: 'Recording formats' },
      { href: '/docs/provenance/', label: 'Provenance' },
      { href: '/docs/config/', label: 'Configuration' },
      { href: '/docs/errors/', label: 'Errors' },
    ],
  },
  {
    group: 'Examples',
    items: [
      { href: '/docs/examples/universal-brain/', label: 'Universal Brain' },
      { href: '/docs/examples/brainof/', label: 'Brain-OF' },
      { href: '/docs/examples/brainomni/', label: 'BrainOmni' },
      { href: '/docs/examples/labram/', label: 'LaBraM' },
      { href: '/docs/examples/cbramod/', label: 'CBraMod' },
      { href: '/docs/examples/biot/', label: 'BIOT' },
      { href: '/docs/examples/bendr/', label: 'BENDR' },
      { href: '/docs/examples/brainbert/', label: 'BrainBERT' },
      { href: '/docs/examples/brant/', label: 'Brant' },
      { href: '/docs/examples/brainlm/', label: 'BrainLM' },
      { href: '/docs/examples/reve/', label: 'REVE' },
      { href: '/docs/examples/luna/', label: 'LUNA' },
    ],
  },
];

export const DOCS_PAGES: DocsNavItem[] = DOCS_NAV.flatMap((g) => g.items);
