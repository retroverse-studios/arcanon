import type { CSSProperties } from 'react';
import type { Dealt } from '../core/reading';
import { CARDS } from '../core/reading';
import type { Place, Spread } from '../core/spreads';
import type { Deck } from './decks';

/** A place's name before its card is turned: the votes in a yes or no do not say which way yet. */
export const ask = (p: Place) => (p.name[0] === p.name[1] ? p.name[0] : p.name[0].split(' says')[0]!);

interface Props {
  spread: Spread;
  deck: Deck;
  cards: Dealt[];
  turned: boolean[];
  picking: boolean;
  chosen: number | null;
  onCard: (place: number) => void;
}

/** The table: a place for each card, and the cards that have been dealt to them. */
export function Board({ spread, deck, cards, turned, picking, chosen, onCard }: Props) {
  const xs = spread.places.map((p) => p.x), ys = spread.places.map((p) => p.y), top = Math.min(...ys);
  const size = { '--cols': Math.max(...xs) + 1, '--rows': Math.max(...ys) - top + 1 } as CSSProperties;
  return (
    <div className="board" style={size} data-places={spread.places.length}>
      <ol className="places">
        {spread.places.map((p, i) => {
          const c = cards[i], up = turned[i] ?? false;
          const at = { '--x': p.x, '--y': p.y - top } as CSSProperties;
          const label = up && c ? p.name[+c.down as 0 | 1] : ask(p);
          return (
            <li key={i} style={at} className={(p.across ? 'across ' : '') + (picking && i === cards.length ? 'next ' : '') + (chosen === i ? 'chosen' : '')}>
              {c ? (
                <button type="button" className={'card' + (up ? ' up' : '')} onClick={() => onCard(i)} disabled={picking}
                  aria-label={up ? `${label}: ${CARDS[c.card]}${c.down ? ', upside down' : ''}` : `${label}: turn it over`}>
                  <span className="turn">
                    <img className={'back' + (deck.dots ? ' dots' : '')} src={deck.back} alt="" draggable={false} />
                    <img className={'face' + (deck.dots ? ' dots' : '') + (c.down ? ' down' : '')} src={up ? deck.face(c.card) : deck.back} alt="" draggable={false} />
                  </span>
                </button>
              ) : <span className="card empty" />}
              <span className="label">{label}</span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
