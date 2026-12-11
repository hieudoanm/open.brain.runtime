import { describe, expect, it } from 'vitest';
import { docText, getDocSlugs, readDoc } from '@/lib/docs';

describe('getDocSlugs', () => {
  it('returns the index and every docs page', () => {
    const slugs = getDocSlugs();
    expect(slugs).toContain('');
    for (const slug of [
      'quickstart',
      'cli',
      'sdk',
      'api',
      'models',
      'formats',
      'provenance',
      'config',
      'errors',
      'examples/bendr',
      'examples/brainof',
    ]) {
      expect(slugs).toContain(slug);
    }
  });

  it('returns unique sorted slugs', () => {
    const slugs = getDocSlugs();
    expect(new Set(slugs).size).toBe(slugs.length);
    expect([...slugs].sort()).toEqual(slugs);
  });
});

describe('readDoc', () => {
  it('reads README.md for the index slug', () => {
    expect(readDoc('')).toContain('brain foundation models');
  });

  it('reads a nested doc', () => {
    expect(readDoc('examples/bendr')).toContain('BENDR');
  });
});

describe('docText', () => {
  it('strips markdown to plain text', () => {
    const text = docText('# Title\n\nSome **bold** [link](https://x.dev).');
    expect(text).toContain('Title');
    expect(text).toContain('bold');
    expect(text).not.toContain('<');
    expect(text).not.toContain('**');
  });

  it('decodes HTML entities', () => {
    expect(docText('a &lt; b &amp; c')).toContain('a < b & c');
  });
});
