import words from './words.json';
import { SPREADS } from './spreads';

export interface Dealt {
  /** 0 to 21 the major arcana, then wands, cups, swords and pentacles, ace to king. */
  card: number;
  down: boolean;
}
export interface Reading {
  spread: number;
  voice: number;
  cards: Dealt[];
}
export interface Part {
  place: string;
  card: number;
  name: string;
  down: boolean;
  words: string;
}

export const CARDS: string[] = words.cards;
export const VOICES: string[] = words.reader.voices.map((v) => v.name);
const end = (s: string) => s + (/[.?!]$/.test(s) ? '' : '.');

/** How many places a link has room for: the cartridge's always five. */
const room = (places: number) => Math.max(5, places);

/**
 * A reading as digits: the spread from 1, then three for each card. A card is its
 * number times 2, and 1 more if it is upside down. The first card has 200 more
 * for each reader after the first. The cartridge's QR code holds the same.
 */
export function toDigits(r: Reading): string {
  const n = room(SPREADS[r.spread]!.places.length);
  let out = String(r.spread + 1);
  for (let i = 0; i < n; i++) {
    const c = r.cards[i];
    out += String((c ? c.card * 2 + +c.down : 0) + (i ? 0 : 200 * r.voice)).padStart(3, '0');
  }
  return out;
}

/** And back. null if no table could have dealt it. */
export function fromDigits(text: string): Reading | null {
  if (!/^[1-9]\d+$/.test(text)) return null;
  const spread = +text[0]! - 1;
  const places = SPREADS[spread]?.places.length;
  if (!places || text.length !== 1 + 3 * room(places)) return null;
  const all = text.slice(1).match(/\d{3}/g)!.map(Number);
  const voice = Math.floor(all[0]! / 200);
  all[0]! %= 200;
  const took = all.slice(0, places);
  if (voice >= VOICES.length || all.slice(places).some(Boolean) || took.some((c) => c >> 1 >= CARDS.length)) return null;
  if (new Set(took.map((c) => c >> 1)).size < places) return null;
  return { spread, voice, cards: took.map((c) => ({ card: c >> 1, down: !!(c & 1) })) };
}

/** What the card in one place says. */
export function part(r: Reading, i: number): Part {
  const c = r.cards[i]!, place = SPREADS[r.spread]!.places[i]!, d = +c.down as 0 | 1;
  return {
    place: place.name[d],
    card: c.card,
    name: CARDS[c.card]!,
    down: c.down,
    words: end(words.words[c.card]![d]![place.kind[d]]!),
  };
}

/** The answer to a yes or no. */
export const verdict = (r: Reading): string | null =>
  r.spread === 3 ? words.verdicts[r.cards.filter((c) => !c.down).length]! : null;
