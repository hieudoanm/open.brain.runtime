import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Markdown, { getDocToc } from '../Markdown';

describe('getDocToc', () => {
  it('extracts h2 headings with slugified ids', () => {
    const toc = getDocToc('cli');
    expect(toc.length).toBeGreaterThan(0);
    for (const item of toc) {
      expect(item.id).toMatch(/^[a-z0-9-]+$/);
      expect(item.label.length).toBeGreaterThan(0);
    }
  });

  it('decodes entities in labels', () => {
    const toc = getDocToc('cli');
    const pull = toc.find((t) => t.label.includes('obr pull'));
    expect(pull).toBeDefined();
    expect(pull!.label).toContain('<id>');
  });
});

describe('Markdown', () => {
  it('renders markdown to HTML', () => {
    const { container } = render(<Markdown slug="quickstart" />);
    expect(container.querySelector('h2')).not.toBeNull();
    expect(container.querySelector('code, pre')).not.toBeNull();
  });

  it('injects heading ids for anchors', () => {
    const { container } = render(<Markdown slug="cli" />);
    expect(container.querySelector('h2[id]')).not.toBeNull();
  });

  it('replaces component placeholders with React nodes', () => {
    render(
      <Markdown
        slug=""
        components={{ Guides: <div>guides-slot</div> }}
      />
    );
    expect(screen.getByText('guides-slot')).toBeInTheDocument();
  });
});
