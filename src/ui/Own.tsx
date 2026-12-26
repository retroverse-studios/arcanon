import { useState } from 'react';
import { CARDS } from '../core/reading';
import type { Dealt } from '../core/reading';
import { SPREADS } from '../core/spreads';

const GROUPS = [['The major arcana', 0, 22], ['Wands', 22, 36], ['Cups', 36, 50], ['Swords', 50, 64], ['Pentacles', 64, 78]] as const;

/** Cards laid out by hand, from a pack somebody has printed or bought. */
export function Own({ spread, onRead }: { spread: number; onRead: (cards: Dealt[]) => void }) {
  const places = SPREADS[spread]!.places;
  const [cards, setCards] = useState<{ card: number | null; down: boolean }[]>(() => places.map(() => ({ card: null, down: false })));
  const set = (i: number, w: Partial<{ card: number | null; down: boolean }>) => setCards(cards.map((c, k) => (k === i ? { ...c, ...w } : c)));
  return (
    <form className="own" onSubmit={(e) => { e.preventDefault(); onRead(cards.map((c) => ({ card: c.card!, down: c.down }))); }}>
      <h1>Your own cards</h1>
      <p>Shuffle your pack, lay out {places.length === 1 ? 'one card' : `${places.length} cards`}, and say which they are.</p>
      {places.map((p, i) => (
        <div key={i}>
          <label>{p.name[0]}
            <select required value={cards[i]!.card ?? ''} onChange={(e) => set(i, { card: e.target.value === '' ? null : +e.target.value })}>
              <option value="">Which card?</option>
              {GROUPS.map(([name, from, to]) => (
                <optgroup key={name} label={name}>
                  {CARDS.slice(from, to).map((c, k) => <option key={c} value={from + k} disabled={cards.some((o, at) => at !== i && o.card === from + k)}>{c}</option>)}
                </optgroup>
              ))}
            </select>
          </label>
          <label className="over"><input type="checkbox" checked={cards[i]!.down} onChange={(e) => set(i, { down: e.target.checked })} /> Upside down</label>
        </div>
      ))}
      <button className="go">Read them</button>
    </form>
  );
}
