import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import type { FC, ReactNode } from 'react';
import Footer from '@/components/molecules/Footer';
import Navbar from '@/components/molecules/Navbar';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

const GITHUB = 'https://github.com/hieudoanm/open.brain.runtime';
const BASE = process.env.NODE_ENV === 'production' ? '/open.brain.runtime' : '';
const LOGO =
  process.env.NODE_ENV === 'production'
    ? '/open.brain.runtime/logo.svg'
    : '/logo.svg';

const NAV_LINKS = [
  { label: 'Downloads', href: '/downloads/' },
  { label: 'Models', href: '/models/' },
  { label: 'Docs', href: '/docs/' },
];

const DESCRIPTION =
  'Run multiple brain foundation models — the Ollama experience for EEG, MEG, iEEG, fMRI and fNIRS models. One CLI, one REST API, one SDK.';

export const metadata: Metadata = {
  metadataBase: new URL('https://hieudoanm.github.io/open.brain.runtime/'),
  title: {
    default: 'open brain runtime — multiple brain foundation models',
    template: '%s — obr',
  },
  description: DESCRIPTION,
  keywords: [
    'brain foundation model',
    'EEG',
    'MEG',
    'iEEG',
    'fMRI',
    'fNIRS',
    'neuroscience',
    'Universal Brain',
    'local inference',
    'Python',
  ],
  authors: [
    {
      name: 'hieudoan',
      url: 'https://github.com/hieudoanm/open.brain.runtime',
    },
  ],
  category: 'science',
  formatDetection: { email: false, telephone: false, address: false },
  openGraph: {
    siteName: 'open brain runtime',
    type: 'website',
    title: 'open brain runtime — multiple brain foundation models',
    description: DESCRIPTION,
    url: 'https://hieudoanm.github.io/open.brain.runtime/',
    images: [`${BASE}/og.png`],
  },
  twitter: { card: 'summary_large_image', images: [`${BASE}/og.png`] },
  icons: {
    icon: [
      { url: `${BASE}/favicon.svg`, type: 'image/svg+xml' },
      { url: `${BASE}/favicon.ico`, sizes: 'any' },
    ],
  },
};

const JSON_LD = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'WebSite',
      name: 'open brain runtime',
      url: 'https://hieudoanm.github.io/open.brain.runtime/',
      description: DESCRIPTION,
    },
    {
      '@type': 'SoftwareApplication',
      name: 'open brain runtime',
      applicationCategory: 'ScientificApplication',
      description: DESCRIPTION,
      url: 'https://hieudoanm.github.io/open.brain.runtime/',
      codeRepository: GITHUB,
      offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' },
    },
  ],
};

interface RootLayoutProps {
  children: ReactNode;
}

const RootLayout: FC<RootLayoutProps> = ({ children }) => (
  <html
    lang="en"
    data-theme="obr-light"
    suppressHydrationWarning
    className={`scroll-smooth antialiased motion-reduce:scroll-auto ${inter.className}`}>
    <body className="bg-base-100 text-base-content m-0 leading-relaxed">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(JSON_LD) }}
      />
      <Navbar logoSrc={LOGO} links={NAV_LINKS} githubUrl={GITHUB} />
      {children}
      <Footer
        name="open.brain.runtime"
        tagline="multiple brain foundation models"
        githubUrl={GITHUB}
      />
    </body>
  </html>
);

export default RootLayout;
