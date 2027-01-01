import { describe, expect, it } from 'vitest';
import cases from './cases.json';
import { CARDS, VOICES, fromDigits, part, toDigits, verdict } from '../src/core/reading';
import { reader, sumUp } from '../src/core/reader';
import { CARTRIDGE, PARTS, READERS, parse } from '../src/core/readers';
import { below, shuffle } from '../src/core/shuffle';
import { ORDER, SPREADS } from '../src/core/spreads';

const flat = (s: string) => s.toUpperCase().replaceAll('.', '').trim();

describe('against the cartridge', () => {
  it('600 readings say what its Python says', () => {
    for (const c of cases) {
      const r = fromDigits(c.link)!;
      expect(r, c.link).not.toBeNull();
      expect(r.voice).toBe(c.voice);
      const parts = r.cards.map((_, i) => part(r, i));
      expect(parts.map((p) => p.name)).toEqual(c.names);
      expect(parts.map((p) => +p.down)).toEqual(c.down);
      expect(parts.map((p) => flat(p.words))).toEqual(c.words.map(flat));
      expect(flat(verdict(r) ?? '')).toBe(flat(c.answer));
      const s = reader(r);
      expect(flat(s ? [s.hello, s.first, s.second, s.adds, s.name, s.words].join(' ') : '')).toBe(flat(c.reader));
      expect(toDigits(r)).toBe(c.link);
    }
  });
});

describe('links', () => {
  it('hold a Celtic Cross too', () => {
    const r = { spread: 5, voice: 2, cards: shuffle(78, true).slice(0, 10) };
    expect(toDigits(r)).toHaveLength(31);
    expect(fromDigits(toDigits(r))).toEqual(r);
  });
  it('name a reader that the cartridge does not have', () => {
    for (let voice = 0; voice < READERS.length; voice++) {
      const r = { spread: 1, voice, cards: shuffle(78, true).slice(0, 3) }, link = toDigits(r);
      expect(link).toMatch(voice < CARTRIDGE ? /^\d+$/ : new RegExp(`^\\d+-${READERS[voice]!.id}$`));
      expect(fromDigits(link)).toEqual(r);
    }
    for (const t of ['1555000000000000-pirate', '1155000000000000-cheeky', '1155000000000000-nobody', '1155000000000000-', '-pirate']) expect(fromDigits(t), t).toBeNull();
  });
  it('that no table could deal are refused', () => {
    for (const t of ['', 'abc', '104000000000000', '0040000000000000', '7040000000000000', '1156000000000000', '1600000000000000',
      '1040001000000000', '2004005006000000', '6040000000000000', '20040100000000001']) expect(fromDigits(t), t).toBeNull();
    expect(fromDigits('1555000000000000')).toEqual({ spread: 0, voice: 2, cards: [{ card: 77, down: true }] });
  });
});

describe('the table', () => {
  it('has every spread once, and every place has words for every card', () => {
    expect([...ORDER].sort()).toEqual(SPREADS.map((s) => s.id));
    for (const s of SPREADS) for (let card = 0; card < 78; card++) for (const down of [false, true]) {
      const cards = s.places.map((_, i) => ({ card: (card + i) % 78, down }));
      cards.forEach((_, i) => expect(part({ spread: s.id, voice: 0, cards }, i).words).toMatch(/\w.*[.?!]$/));
    }
  });
  it('the reader always has something to say about ten cards', () => {
    for (let i = 0; i < 3000; i++) {
      const s = sumUp(shuffle(i % 2 ? 78 : 22, i % 5 > 0).slice(0, 10), i % VOICES.length);
      expect(Object.values(s).every((v) => v !== undefined && v !== 'undefined.')).toBe(true);
    }
  });
});

describe('the readers', () => {
  it('each have every line, and none has a dash or a loose end', () => {
    const files = import.meta.glob<string>('../src/core/readers/*.txt', { query: '?raw', import: 'default', eager: true });
    expect(Object.keys(files)).toHaveLength(READERS.length - CARTRIDGE);
    expect(new Set(READERS.map((r) => r.id)).size).toBe(READERS.length);
    for (const [name, text] of Object.entries(files)) {
      const w = parse(text);
      for (const [k, n] of Object.entries(PARTS)) expect([name, k, w[k as keyof typeof PARTS].length]).toEqual([name, k, n]);
      for (const t of Object.entries(w).flatMap(([k, l]) => (k === 'adds' ? [] : l))) expect([t, t.length < 120 && /[.!?]$/.test(t) && !/[\u2013\u2014]/.test(t)]).toEqual([t, true]);
    }
  });
  it('the numbers and the suits are in the right order', () => {
    const number = ['ace', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
    const suit = [/./, /wand|stick|sta(ff|ves)/i, /cup/i, /sword|blade/i, /coin|pentacle/i];
    for (const r of READERS) {
      number.forEach((n, i) => expect(r.second[20 + i]!.toLowerCase(), r.id).toContain(n));
      for (let k = 1; k < 5; k++) for (let i = 0; i < 4; i++) expect(r.first[4 * k + i], r.id).toMatch(suit[k]!);
    }
  });
  it('the librarian gives the plain meaning', () => {
    const voice = READERS.findIndex((r) => r.id === 'straight');
    expect(part({ spread: 1, voice, cards: [{ card: 0, down: false }, { card: 13, down: false }, { card: 77, down: true }] }, 1).words).toBe('An ending that makes room.');
  });
});

describe('the shuffle', () => {
  it('has every card once', () => {
    expect(shuffle(78, true).map((c) => c.card).sort((a, b) => a - b)).toEqual(CARDS.map((_, i) => i));
    expect(shuffle(22, false).some((c) => c.down)).toBe(false);
  });
  it('throws away the rolls that would favour low cards', () => {
    const rolls = [2 ** 32 - 1, 7];
    expect(below(6, () => rolls.shift()!)).toBe(1);
  });
  it('puts every card in every place as often as any other', () => {
    const deals = 60_000, n = 22, seen = Array.from({ length: n * n }, () => 0);
    let turned = 0;
    for (let d = 0; d < deals; d++) shuffle(n, true).forEach((c, at) => { seen[at * n + c.card]!++; turned += +c.down; });
    const want = deals / n, chi = seen.reduce((s, v) => s + (v - want) ** 2 / want, 0), free = (n - 1) ** 2;
    expect(chi).toBeLessThan(free + 5 * Math.sqrt(2 * free));       // about 1 in a million by chance
    expect(Math.abs(turned / (deals * n) - 0.5)).toBeLessThan(0.0025);
  });
});
