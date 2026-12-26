import { describe, expect, it } from 'vitest';
import { fromDigits } from '../src/core/reading';
import { back, KEY, merge, pack, put, read, take } from '../src/core/shelf';

const box = (start: Record<string, string> = {}) => ({ m: start, getItem(k: string) { return this.m[k] ?? null; }, setItem(k: string, v: string) { this.m[k] = v; } });
const ONE = '5516019118000000', TWO = '2010020030000000';

describe('the shelf', () => {
  it('is given links that hold a reading', () => { expect(fromDigits(ONE) && fromDigits(TWO)).toBeTruthy(); });
  it('saves, changes, deletes and puts back', () => {
    const b = box(), a = put(b, { id: null, cards: ONE, asked: ' Tea? ', note: '' }), c = put(b, { id: null, cards: TWO, asked: '', note: 'x' });
    expect(read(b).map((r) => r.id)).toEqual([c.id, a.id]);
    const d = put(b, { ...a, note: 'It was coffee.' });
    expect(read(b)[1]).toEqual({ ...a, asked: 'Tea?', note: 'It was coffee.' });
    expect(d.saved).toBe(a.saved);
    take(b, c.id);
    expect(read(b)).toHaveLength(1);
    back(b, c, 0);
    expect(read(b)[0]).toEqual(c);
  });
  it('goes into an archive and out again, once', () => {
    const b = box(), n = box();
    put(b, { id: null, cards: ONE, asked: 'Tea?', note: 'Yes.' });
    const file = pack(read(b));
    expect(JSON.parse(file).reports[0].report.length).toBeGreaterThan(1);
    expect(merge(n, file)).toEqual({ added: 1, had: 0, bad: 0 });
    expect(merge(n, file)).toEqual({ added: 0, had: 1, bad: 0 });
    expect(read(n)).toEqual(read(b));
  });
  it("reads an archive from the cartridge's page", () => {
    const b = box();
    expect(merge(b, JSON.stringify({ kind: 'arcanon-2600-readings', version: 1, reports: [{ id: 'q', cards: ONE, asked: 'Hm', saved: '2026-12-25T01:00:00.000Z', report: {} }] })).added).toBe(1);
    expect(read(b)[0]!.note).toBe('');
  });
  it('is not upset by rubbish', () => {
    expect(read(box({ [KEY]: '{' }))).toEqual([]);
    expect(read(box({ [KEY]: '[null,4,{"id":"a"},{"id":"a","cards":"999"}]' }))).toEqual([]);
    expect(() => merge(box(), '{}')).toThrow();
    expect(merge(box(), '{"reports":[7]}').bad).toBe(1);
  });
});
