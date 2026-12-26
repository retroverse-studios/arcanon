import { type CSSProperties, useRef, useState } from 'react';
import { CARDS, fromDigits } from '../core/reading';
import { type Saved, back, merge, pack, read, take } from '../core/shelf';
import { SPREADS } from '../core/spreads';
import type { Deck } from './decks';

export const day = (iso: string) => new Date(iso).toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' });

/** The readings kept in this browser. */
export function Shelf({ list, deck: deckOf, onList, onOpen }: { list: Saved[]; deck: (voice: number) => Deck; onList: (l: Saved[]) => void; onOpen: (r: Saved) => void }) {
  const [note, setNote] = useState(''), [gone, setGone] = useState<{ r: Saved; at: number } | null>(null), file = useRef<HTMLInputElement>(null);
  const attempt = (f: () => void) => { try { f(); } catch { setNote('This browser would not change what it has stored. Nothing was changed.'); } };
  const save = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([pack(list)], { type: 'application/json' }));
    a.download = `arcanon-readings-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  const load = async (f: File | undefined) => {
    if (!f) return;
    setGone(null);
    try {
      const n = merge(localStorage, await f.text());
      onList(read(localStorage));
      setNote([`${n.added} added.`, n.had && `${n.had} already here.`, n.bad && `${n.bad} could not be read.`].filter(Boolean).join(' '));
    } catch { setNote('That file is not an ARCANON archive, or this browser will not store it. Nothing was changed.'); }
  };
  return (
    <section className="shelf" id="readings" aria-labelledby="shelf-name">
      <h2 id="shelf-name">Your readings</h2>
      <p className="kept">They stay in this browser, on this device, and are never sent anywhere. If you clear the browser's data they go too, so keep an archive if they matter to you.</p>
      {list.length === 0 && <p>Nothing saved yet. You can save a reading once all its cards are turned over.</p>}
      <ul>
        {list.map((r, at) => {
          const g = fromDigits(r.cards)!, deck = deckOf(g.voice), names = g.cards.map((c) => CARDS[c.card] + (c.down ? ', upside down' : '')).join('; ');
          return (
            <li key={r.id}>
              <button type="button" className="open" onClick={() => onOpen(r)}>
                <span className="row" style={{ '--lap': `${Math.min(0.3, (10.6 - 3.2 * g.cards.length) / Math.max(1, g.cards.length - 1))}rem` } as CSSProperties}>{g.cards.map((c) => <img key={c.card} src={deck.small(c.card)} alt="" loading="lazy" className={(deck.dots ? 'dots' : '') + (c.down ? ' down' : '')} />)}</span>
                <span><b>{r.asked || names}</b>{SPREADS[g.spread]!.name}, {day(r.saved)}{r.note && <i>{r.note}</i>}</span>
              </button>
              <button type="button" aria-label={`Delete: ${r.asked || names}`} onClick={() => attempt(() => { onList(take(localStorage, r.id)); setGone({ r, at }); setNote(`Deleted: ${r.asked || names}.`); })}>Delete</button>
            </li>
          );
        })}
      </ul>
      <p className="said-so" role="status">{note}{gone && <button type="button" onClick={() => attempt(() => { onList(back(localStorage, gone.r, gone.at)); setGone(null); setNote('It is back.'); })}>Undo</button>}</p>
      <div className="after">
        {list.length > 0 && <button type="button" onClick={save}>Save an archive</button>}
        <button type="button" onClick={() => file.current?.click()}>Load an archive</button>
        <input ref={file} type="file" accept=".json,application/json" hidden onChange={(e) => { void load(e.target.files?.[0]); e.target.value = ''; }} />
      </div>
    </section>
  );
}
