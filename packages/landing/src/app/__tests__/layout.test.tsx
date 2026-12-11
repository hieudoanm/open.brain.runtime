import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import RootLayout from '../layout';

describe('RootLayout', () => {
  it('renders children inside the document', () => {
    render(
      <RootLayout>
        <p>page content</p>
      </RootLayout>
    );
    expect(screen.getByText('page content')).toBeInTheDocument();
  });

  it('renders the navbar links and footer', () => {
    render(
      <RootLayout>
        <p>content</p>
      </RootLayout>
    );
    for (const label of ['Downloads', 'Models', 'Docs']) {
      expect(screen.getAllByRole('link', { name: label }).length).toBeGreaterThan(0);
    }
    expect(
      screen.getByText(/multiple brain foundation models/i)
    ).toBeInTheDocument();
  });

  it('emits JSON-LD structured data', () => {
    const { container } = render(
      <RootLayout>
        <p>content</p>
      </RootLayout>
    );
    const script = container.querySelector('script[type="application/ld+json"]');
    expect(script).not.toBeNull();
    const json = JSON.parse(script!.innerHTML);
    expect(json['@graph'][0]['@type']).toBe('WebSite');
    expect(json['@graph'][1]['@type']).toBe('SoftwareApplication');
  });
});
