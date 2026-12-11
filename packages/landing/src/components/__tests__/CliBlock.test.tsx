import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import CliBlock from '../CliBlock';

describe('CliBlock', () => {
  beforeEach(() => {
    Object.assign(navigator, {
      clipboard: { writeText: vi.fn().mockResolvedValue(undefined) },
    });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders the command lines', () => {
    render(<CliBlock lines={['$ obr version', 'obr 0.1.0']} />);
    expect(screen.getByText(/obr version/)).toBeInTheDocument();
  });

  it('copies the joined lines to the clipboard', async () => {
    render(<CliBlock label="terminal" lines={['$ obr ps', '$ obr rm x']} />);
    fireEvent.click(screen.getByRole('button', { name: /copy to clipboard/i }));
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith(
      '$ obr ps\n$ obr rm x'
    );
    expect(await screen.findByText(/copied/)).toBeInTheDocument();
  });

  it('hides the copy button when no label is given', () => {
    render(<CliBlock lines={['plain']} />);
    expect(
      screen.queryByRole('button', { name: /copy to clipboard/i })
    ).not.toBeInTheDocument();
  });
});
