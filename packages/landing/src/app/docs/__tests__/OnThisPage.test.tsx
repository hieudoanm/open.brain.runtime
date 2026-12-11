import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import OnThisPage from '../OnThisPage';

const ITEMS = [
  { id: 'first', label: 'First section' },
  { id: 'second', label: 'Second section' },
];

describe('OnThisPage', () => {
  it('renders anchor links for each item', () => {
    render(<OnThisPage items={ITEMS} />);
    expect(screen.getByText('On this page')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'First section' })).toHaveAttribute(
      'href',
      '#first'
    );
    expect(screen.getByRole('link', { name: 'Second section' })).toHaveAttribute(
      'href',
      '#second'
    );
  });

  it('handles an empty item list', () => {
    render(<OnThisPage items={[]} />);
    expect(screen.getByText('On this page')).toBeInTheDocument();
  });
});
