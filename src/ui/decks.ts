import { VOICES } from '../core/reading';
import { FINISHED } from './painted';

/** The packs of pictures. Each has card-00 to card-77 and card-back. */
export interface Deck {
  id: string;
  name: string;
  about: string;
  /** Whose pack it is. */
  reader: string;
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
const painted = (id: string, name: string, about: string, reader: string): Deck => ({
  id, name, about, reader, dots: false,
  face: (n) => `${base}${id}/card-${two(n)}.webp`,
  small: (n) => `${base}${id}/small/card-${two(n)}.webp`,
  back: `${base}${id}/card-back.webp`,
  print: `${import.meta.env.BASE_URL}print/${name.toLowerCase().replace(' ', '-')}`,
});
const ALL: Deck[] = [
  painted('linocut', 'Sideshow', 'The look of a linocut, in five inks', 'Cheeky'),
  painted('kitchen', 'Kitchen Table', 'Painted like an old storybook', 'Warm'),
  painted('hours', 'Small Hours', 'The look of gold ink on black paper', 'Mysterious'),
  {
    id: 'cartridge', name: 'Atari', about: 'Dots, from the cartridge', reader: '', dots: true,
    face: (n) => `${base}cartridge/card-${two(n)}.png`,
    small: (n) => `${base}cartridge/card-${two(n)}.png`,
    back: `${base}cartridge/card-back.png`,
    print: 'https://arcanon-2600.retroverse.studio/print/arcanon-deck-78',
  },
];
export const DECKS = ALL.filter((d) => !d.reader || FINISHED.has(d.id));

/** The pack that was chosen, or else the reader's own. */
export const deckFor = (chosen: string, voice: number): Deck =>
  DECKS.find((d) => d.id === chosen) ?? DECKS.find((d) => d.reader === VOICES[voice]) ?? DECKS[0]!;

/** The reader's portrait. */
export const portrait = (voice: string) => `${import.meta.env.BASE_URL}art/${voice.toLowerCase()}.webp`;

const KEY = 'arcanon-pack';
/** The pack chosen last time. Nothing means the reader's own. */
export function savedDeck(): string {
  try { return localStorage.getItem(KEY) ?? ''; } catch { return ''; }
}
export function saveDeck(id: string) {
  try { localStorage.setItem(KEY, id); } catch { /* a browser may refuse */ }
}
