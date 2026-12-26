import type { CSSProperties } from 'react';
import { VOICES } from '../core/reading';
import { ORDER, SPREADS } from '../core/spreads';
import { DECKS, portrait } from './decks';

export interface Wishes { asked: string; spread: number; voice: number; all: boolean; turned: boolean; deck: number }
const MANNER = ['So many sticks. Somebody has plans.', 'All upside down. Never mind. So are bats.', 'The cards disagree. One of them is smiling.'];

/** Before the cards: a question, a spread and somebody to read for you. */
export function Sit({ wishes, onChange, onReady, onOwn }: { wishes: Wishes; onChange: (w: Wishes) => void; onReady: () => void; onOwn: () => void }) {
  const set = (w: Partial<Wishes>) => onChange({ ...wishes, ...w });
  return (
    <form className="sit" onSubmit={(e) => { e.preventDefault(); onReady(); }}>
      <div className="seat">
        <img src={`${import.meta.env.BASE_URL}art/seat.webp`} alt="" />
        <div className="mind">
          <label>
            <span>What is on your mind?</span>
            <input value={wishes.asked} maxLength={140} autoComplete="off" placeholder="You can keep it to yourself" onChange={(e) => set({ asked: e.target.value })} />
          </label>
          <button className="go">Take the cards</button>
        </div>
      </div>
      <fieldset className="who">
        <legend>Who reads for you</legend>
        <div className="readers">
          {VOICES.map((v, i) => (
            <label key={v}>
              <input type="radio" name="voice" checked={wishes.voice === i} onChange={() => set({ voice: i })} />
              <img src={portrait(v)} alt="" width={720} height={720} />
              <span><b>{v}</b>“{MANNER[i]}”</span>
            </label>
          ))}
        </div>
      </fieldset>
      <fieldset>
        <legend>Lay the cards out</legend>
        <div className="spreads">
          {ORDER.map((id) => {
            const s = SPREADS[id]!, top = Math.min(...s.places.map((p) => p.y));
            const size = { '--cols': Math.max(...s.places.map((p) => p.x)) + 1, '--rows': Math.max(...s.places.map((p) => p.y)) - top + 1, '--back': `url(${new URL(DECKS[wishes.deck]!.back, document.baseURI)})` } as CSSProperties;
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
        <legend>Which pack</legend>
        <div className="packs">
          {DECKS.map((d, i) => (
            <label key={d.id}>
              <input type="radio" name="pack" checked={wishes.deck === i} onChange={() => set({ deck: i })} />
              <span className="peek" aria-hidden="true">{[17, 0].map((c) => <img key={c} src={d.face(c)} alt="" className={d.dots ? 'dots' : ''} />)}</span>
              <span><b>{d.name}</b>{d.about}</span>
            </label>
          ))}
        </div>
        <p className="toprint">Print the {DECKS[wishes.deck]!.name} pack and cut it out: <a href={DECKS[wishes.deck]!.print + '-a4.pdf'}>A4</a> or <a href={DECKS[wishes.deck]!.print + '-letter.pdf'}>US Letter</a> (PDF). All 78 cards, with backs.</p>
      </fieldset>
      <div className="last">
        <div className="extras">
        <label><input type="checkbox" checked={wishes.all} onChange={(e) => set({ all: e.target.checked })} /> All 78 cards, not only the 22 famous ones</label>
        <label><input type="checkbox" checked={wishes.turned} onChange={(e) => set({ turned: e.target.checked })} /> Some may come upside down</label>
        </div>
        <div className="after"><button className="go">Take the cards</button><button type="button" onClick={onOwn}>I have my own cards</button></div>
      </div>
    </form>
  );
}
