import words from './words.json';
import { READERS } from './readers';
import type { Dealt, Reading } from './reading';
import { CARDS } from './reading';
import { SPREADS } from './spreads';

export interface Summing {
  hello: string;
  /** What most of the cards are. */
  first: string;
  /** One thing more. */
  second: string;
  adds: string;
  /** The card they all add up to, and what it says. */
  card: number;
  name: string;
  words: string;
}
const end = (s: string) => s + (/[.?!]$/.test(s) ? '' : '.');
const NONE = 5, ALL_OVER = 9;

/**
 * What the reader makes of the whole table. The rules are the cartridge's, in its
 * tools/reader.py: what more than half the cards are, one remark, and the one
 * card they add up to. With ten cards on the table two people, or a number that
 * comes twice, is nothing to remark on, so it takes four and three.
 */
export function sumUp(cards: Dealt[], voice: number): Summing {
  const n = cards.length, big = n > 5, v = READERS[voice]!;
  const most = (counts: number[]) => counts.findIndex((c) => 2 * c > n);
  const suit = [0, 0, 0, 0, 0], part = [0, 0, 0], ranks = new Map<number, number>();
  let total = 0, key = 0, down = 0, faces = 0, again = -1;
  for (const c of cards) {
    key += 2 * c.card + +c.down;
    down += +c.down;
    if (c.card < 22) {
      suit[0]!++;
      part[c.card < 8 ? 0 : c.card < 15 ? 1 : 2]!++;
      total += c.card;
      continue;
    }
    const rank = (c.card - 22) % 14;
    suit[1 + Math.floor((c.card - 22) / 14)]!++;
    total += rank + 1;
    if (rank > 9) faces++;
    else {
      ranks.set(rank, (ranks.get(rank) ?? 0) + 1);
      if (ranks.get(rank)! >= (big ? 3 : 2)) again = rank;
    }
  }
  while (total > 22) total = Math.floor(total / 10) + (total % 10);
  const card = total % 22;
  const kind = suit[0] === n ? (most(part) < 0 ? ALL_OVER : 6 + most(part)) : most(suit) < 0 ? NONE : most(suit);
  const also = !down ? 0 : down === n ? 1 : faces >= (big ? 4 : 2) ? 4 : again >= 0 ? -1 : 2 * down > n ? 2 : 3;
  return {
    hello: end(v.hello[(key >> 4) % 4]!),
    first: end(v.first[4 * kind + (key % 4)]!),
    second: end(v.second[also < 0 ? 20 + again : 4 * also + ((key >> 2) % 4)]!),
    adds: v.adds,
    card,
    name: CARDS[card]!,
    words: end(v.cards?.[card] ?? words.words[card]![0]![0]!),
  };
}

export const reader = (r: Reading): Summing | null => (SPREADS[r.spread]!.reader ? sumUp(r.cards, r.voice) : null);
