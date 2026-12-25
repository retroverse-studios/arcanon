import type { CSSProperties } from 'react';
import { VOICES } from '../core/reading';
import { ORDER, SPREADS } from '../core/spreads';

export interface Wishes { asked: string; spread: number; voice: number; all: boolean; turned: boolean }
const MANNER = ['So many sticks. Somebody has plans.', 'All upside down. Never mind. So are bats.', 'The cards disagree. One of them is smiling.'];

/** Before the cards: a question, a spread and somebody to read for you. */
export function Sit({ wishes, onChange, onReady }: { wishes: Wishes; onChange: (w: Wishes) => void; onReady: () => void }) {
  const set = (w: Partial<Wishes>) => onChange({ ...wishes, ...w });
  return (
    <form className="sit" onSubmit={(e) => { e.preventDefault(); onReady(); }}>
      <label className="mind">
        <span>What is on your mind?</span>
        <input value={wishes.asked} maxLength={140} autoComplete="off" placeholder="You can keep it to yourself" onChange={(e) => set({ asked: e.target.value })} />
      </label>
      <fieldset>
        <legend>Lay the cards out</legend>
        <div className="spreads">
          {ORDER.map((id) => {
            const s = SPREADS[id]!, top = Math.min(...s.places.map((p) => p.y));
            const size = { '--cols': Math.max(...s.places.map((p) => p.x)) + 1, '--rows': Math.max(...s.places.map((p) => p.y)) - top + 1 } as CSSProperties;
            return (
              <label key={id} className="spread">
                <input type="radio" name="spread" checked={wishes.spread === id} onChange={() => set({ spread: id })} />
                <span className="mini" style={size} aria-hidden="true">
                  {s.places.map((p, i) => <i key={i} className={p.across ? 'across' : ''} style={{ '--x': p.x, '--y': p.y - top } as CSSProperties} />)}
                </span>
                <span><b>{s.name}</b>{s.about}</span>
              </label>
            );
          })}
        </div>
      </fieldset>
      <fieldset>
        <legend>Who reads for you</legend>
        <div className="readers">
          {VOICES.map((v, i) => (
            <label key={v}>
              <input type="radio" name="voice" checked={wishes.voice === i} onChange={() => set({ voice: i })} />
              <span><b>{v}</b>“{MANNER[i]}”</span>
            </label>
          ))}
        </div>
      </fieldset>
      <div className="extras">
        <label><input type="checkbox" checked={wishes.all} onChange={(e) => set({ all: e.target.checked })} /> All 78 cards, not only the 22 famous ones</label>
        <label><input type="checkbox" checked={wishes.turned} onChange={(e) => set({ turned: e.target.checked })} /> Some may come upside down</label>
      </div>
      <button className="go">Take the cards</button>
    </form>
  );
}
