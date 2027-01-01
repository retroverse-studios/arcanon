import words from './words.json';

/** Somebody who sums up the table. The first three are the cartridge's. */
export interface Reader {
  /** What a link calls them. */
  id: string;
  name: string;
  /** A line of theirs, for choosing by. */
  manner: string;
  hello: string[];
  adds: string;
  /** What most of the cards are: ten kinds, four lines each. */
  first: string[];
  /** One thing more: five kinds, four lines each, and then one for each number that comes twice. */
  second: string[];
  /** What the 22 big cards say, when the table adds up to one. The cartridge's readers use the card's own line. */
  cards?: string[];
}
/** The parts of a reader's file, in order, and how many lines each has. */
export const PARTS = {
  hello: 4, manner: 1, adds: 1,
  big: 4, wands: 4, cups: 4, swords: 4, coins: 4, mixed: 4, early: 4, middle: 4, late: 4, 'all over': 4,
  upright: 4, turned: 4, 'most turned': 4, 'most upright': 4, faces: 4, numbers: 10,
  cards: 22,
};
type Part = keyof typeof PARTS;
const FIRST: Part[] = ['big', 'wands', 'cups', 'swords', 'coins', 'mixed', 'early', 'middle', 'late', 'all over'];
const SECOND: Part[] = ['upright', 'turned', 'most turned', 'most upright', 'faces', 'numbers'];

/** A line that starts with # names a part, and the lines under it belong to it. */
export function parse(text: string): Record<Part, string[]> {
  const w = Object.fromEntries(Object.keys(PARTS).map((k) => [k, [] as string[]])) as Record<Part, string[]>;
  let part: string[] | undefined;
  for (const line of text.split('\n').map((l) => l.trim())) {
    if (line.startsWith('# ')) part = w[line.slice(2) as Part];
    else if (line) part?.push(line);
  }
  return w;
}
const files = import.meta.glob<string>('./readers/*.txt', { query: '?raw', import: 'default', eager: true });
const told = (id: string, name: string): Reader => {
  const w = parse(files[`./readers/${id}.txt`] ?? '');
  return { id, name, manner: w.manner[0] ?? '', hello: w.hello, adds: w.adds[0] ?? '', first: FIRST.flatMap((k) => w[k]), second: SECOND.flatMap((k) => w[k]), cards: w.cards };
};
const MANNER = ['So many sticks. Somebody has plans.', 'All upside down. Never mind. So are bats.', 'The cards disagree. One of them is smiling.'];

export const CARTRIDGE = words.reader.voices.length;
/** A saved reading or a link finds a reader by id, so a new one can go anywhere after the first three. */
export const READERS: Reader[] = [
  ...words.reader.voices.map((v, i) => ({ ...v, id: v.name.toLowerCase(), manner: MANNER[i]! })),
  told('straight', 'Librarian'),
  told('pirate', 'Pirate captain'),
  told('bard', 'Shakespearean player'),
  told('bubble', 'Bubblegum bestie'),
  told('professor', 'Emeritus professor'),
  told('politician', 'Campaigning politician'),
  told('noir', 'Noir detective'),
  told('grandma', 'Loving grandmother'),
  told('sportscaster', 'Sports commentator'),
  told('robot', 'Extremely literal robot'),
  told('dj', 'Late-night cosmic DJ'),
];
