/** The packs of pictures. Each has card-00 to card-77 and card-back. */
export interface Deck {
  id: string;
  name: string;
  /** Drawn in dots: keep them sharp. */
  dots: boolean;
  face: (card: number) => string;
  back: string;
}
const base = import.meta.env.BASE_URL + 'cards/';
export const DECKS: Deck[] = [
  {
    id: 'cartridge',
    name: 'The cartridge’s cards',
    dots: true,
    face: (n) => `${base}cartridge/card-${String(n).padStart(2, '0')}.png`,
    back: `${base}cartridge/card-back.png`,
  },
];
