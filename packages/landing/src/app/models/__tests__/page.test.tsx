import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Models, { metadata } from '../page';

describe('Models', () => {
  it('exports metadata with a canonical', () => {
    expect(metadata.title).toBe('Models');
    expect(metadata.alternates?.canonical).toBe('/models/');
  });

  it('renders the registry through the browser', () => {
    const { container } = render(<Models />);
    expect(
      screen.getByRole('heading', { name: 'Models' })
    ).toBeInTheDocument();
    expect(container.textContent).toMatch(/Found \d+ \/ \d+ models/);
    expect(screen.getByText('universal-brain')).toBeInTheDocument();
    expect(screen.getByText('brainof')).toBeInTheDocument();
    expect(screen.getByText('brainlm')).toBeInTheDocument();
  });
});
