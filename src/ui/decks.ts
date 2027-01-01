import { READERS } from '../core/readers';
import { FINISHED } from './painted';

/** The packs of pictures. Each has card-00 to card-77 and card-back. */
export interface Deck {
  id: string;
  name: string;
  about: string;
  /** Whose pack it is, by their ids. */
  readers: string[];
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
const painted = (id: string, name: string, about: string, readers: string[]): Deck => ({
  id, name, about, readers, dots: false,
  face: (n) => `${base}${id}/card-${two(n)}.webp`,
  small: (n) => `${base}${id}/small/card-${two(n)}.webp`,
  back: `${base}${id}/card-back.webp`,
  print: `${import.meta.env.BASE_URL}print/${name.toLowerCase().replace(' ', '-')}`,
});
const ALL: Deck[] = [
  painted('linocut', 'Sideshow', 'The look of a linocut, in five inks', ['cheeky', 'pirate', 'bubble', 'politician', 'sportscaster', 'robot']),
  painted('kitchen', 'Kitchen Table', 'Painted like an old storybook', ['warm', 'straight', 'grandma', 'bard', 'professor']),
  painted('hours', 'Small Hours', 'The look of gold ink on black paper', ['mysterious', 'noir', 'dj']),
  {
    id: 'cartridge', name: 'Atari', about: 'Dots, from the cartridge', readers: [], dots: true,
    face: (n) => `${base}cartridge/card-${two(n)}.png`,
    small: (n) => `${base}cartridge/card-${two(n)}.png`,
    back: `${base}cartridge/card-back.png`,
    print: 'https://arcanon-2600.retroverse.studio/print/arcanon-deck-78',
  },
];
export const DECKS = ALL.filter((d) => !d.readers.length || FINISHED.has(d.id));

/** The pack that was chosen, or else the reader's own. */
export const deckFor = (chosen: string, voice: number): Deck =>
  DECKS.find((d) => d.id === chosen) ?? DECKS.find((d) => d.readers.includes(READERS[voice]!.id)) ?? DECKS[0]!;

/** The reader's face, for a small button. */
export const small = (voice: number) => `${import.meta.env.BASE_URL}art/small/${READERS[voice]!.id}.webp`;
/** The reader's portrait. */
export const portrait = (voice: number) => `${import.meta.env.BASE_URL}art/${READERS[voice]!.id}.webp`;

const KEY = 'arcanon-pack';
/** The pack chosen last time. Nothing means the reader's own. */
export function savedDeck(): string {
  try { return localStorage.getItem(KEY) ?? ''; } catch { return ''; }
}
export function saveDeck(id: string) {
  try { localStorage.setItem(KEY, id); } catch { /* a browser may refuse */ }
}
