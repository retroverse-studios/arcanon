import { PAINTED } from './painted';

/** The packs of pictures. Each has card-00 to card-77 and card-back. */
export interface Deck {
  id: string;
  name: string;
  about: string;
  /** Drawn in dots: keep them sharp. */
  dots: boolean;
  face: (card: number) => string;
  /** The same, for a thumbnail. */
  small: (card: number) => string;
  back: string;
  /** What its files to print begin with. */
  print: string;
}
const base = import.meta.env.BASE_URL + 'cards/';
const two = (n: number) => String(n).padStart(2, '0');
export const DECKS: Deck[] = [
  {
    id: 'linocut',
    name: 'Sideshow',
    about: 'Linocuts: carved, then printed in five inks',
    dots: false,
    face: (n) => (PAINTED.has(n) ? `${base}linocut/card-${two(n)}.webp` : `${base}cartridge/card-${two(n)}.png`),
    small: (n) => (PAINTED.has(n) ? `${base}linocut/small/card-${two(n)}.webp` : `${base}cartridge/card-${two(n)}.png`),
    back: `${base}linocut/card-back.webp`,
    print: `${import.meta.env.BASE_URL}print/sideshow`,
  },
  {
    id: 'cartridge',
    name: 'Atari',
    about: 'Dots, from the cartridge',
    dots: true,
    face: (n) => `${base}cartridge/card-${two(n)}.png`,
    small: (n) => `${base}cartridge/card-${two(n)}.png`,
    back: `${base}cartridge/card-back.png`,
    print: 'https://arcanon-2600.retroverse.studio/print/arcanon-deck-78',
  },
];

/** The reader's portrait. */
export const portrait = (voice: string) => `${import.meta.env.BASE_URL}art/${voice.toLowerCase()}.webp`;

const KEY = 'arcanon-pack';
export function savedDeck(): number {
  try { return Math.max(0, DECKS.findIndex((d) => d.id === localStorage.getItem(KEY))); } catch { return 0; }
}
export function saveDeck(at: number) {
  try { localStorage.setItem(KEY, DECKS[at]!.id); } catch { /* a browser may refuse */ }
}
