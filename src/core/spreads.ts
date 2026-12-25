import words from './words.json';

/** Which of a card's five readings a place takes. */
export const KIND = { is: 0, snag: 1, help: 2, try: 3, was: 4 } as const;

export interface Place {
  /** The place's name, with its card the right way up and upside down. */
  name: [string, string];
  kind: [number, number];
  /** Where it lies on the table, in card widths and heights from the top left. */
  x: number;
  y: number;
  /** The Celtic Cross's second card lies across the first. */
  across?: boolean;
}
export interface Spread {
  /** Its number in a link. The first five are the cartridge's, and stay as they are. */
  id: number;
  name: string;
  about: string;
  places: Place[];
  /** Whether the reader sums up at the end. */
  reader: boolean;
}

const ROW = [[0], [0, 1, 2]] as const;
const SHAPE: [number, number][][] = [
  ROW[0].map((x) => [x, 0]),
  ROW[1].map((x) => [x, 0]),
  [[1, 0.55], [0, 0.55], [2, 0.55], [1, 1.65], [1, -0.55]],
  ROW[1].map((x) => [x, 0]),
  ROW[1].map((x) => [x, 0]),
];
const ABOUT = [
  'A thought for the day',
  'The situation, the snag and a suggestion',
  'The heart of it, what is behind it, what helps, the snag and a suggestion',
  'Three cards vote. As fair as tossing three coins',
  'What was, how things are, and something to try next',
];

const cartridge: Spread[] = words.spreads.map((s, id) => ({
  id,
  name: s.name,
  about: ABOUT[id]!,
  reader: words.reader.for.includes(id),
  places: s.places.map((p, i) => {
    const [up, down] = words.places[p] as [[string, number], [string, number]];
    const [x, y] = SHAPE[id]![i]!;
    return { name: [up[0], down[0]], kind: [up[1], down[1]], x, y };
  }),
}));

const at = (name: string, kind: number, x: number, y: number, across = false): Place => ({
  name: [name, name], kind: [kind, kind], x, y, across,
});

/**
 * The Celtic Cross, laid out as A. E. Waite gave it in 1910. His tenth card is
 * "what will come". Nothing here predicts, so ours is something to take away.
 */
const celtic: Spread = {
  id: 5,
  name: 'Celtic Cross',
  about: 'Ten cards, for when you have a cup of tea and a while to sit',
  reader: true,
  places: [
    at('The heart of it', KIND.is, 1, 1),
    at('What crosses it', KIND.snag, 1, 1, true),
    at('Above it', KIND.help, 1, 0),
    at('Beneath it', KIND.is, 1, 2),
    at('Behind you', KIND.was, 0, 1),
    at('In front of you', KIND.try, 2, 1),
    at('You', KIND.is, 3.25, 2.4),
    at('People around you', KIND.help, 3.25, 1.4),
    at('Hope or fear', KIND.snag, 3.25, 0.4),
    at('To take away', KIND.try, 3.25, -0.6),
  ],
};

export const SPREADS: Spread[] = [...cartridge, celtic];
/** The order they are offered in. */
export const ORDER: number[] = [...words.order, 5];
