import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Downloads, { metadata } from '../page';

describe('Downloads', () => {
  it('exports metadata with a canonical', () => {
    expect(metadata.title).toBe('Downloads');
    expect(metadata.alternates?.canonical).toBe('/downloads/');
  });

  it('renders install methods for uv and source', () => {
    render(<Downloads />);
    expect(
      screen.getByRole('heading', { name: /download obr/i })
    ).toBeInTheDocument();
    expect(screen.getAllByText(/uv tool install/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/open_brain_runtime/).length).toBeGreaterThan(0);
    expect(screen.getByText(/git clone/)).toBeInTheDocument();
  });

  it('renders the serve command and agent prompt', () => {
    render(<Downloads />);
    expect(screen.getByText(/obr serve --port 11435/)).toBeInTheDocument();
    expect(screen.getByText(/Set up obr/)).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: /read the docs/i })
    ).toHaveAttribute('href', '/docs');
  });
});
