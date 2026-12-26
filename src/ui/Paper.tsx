import { CARDS, type Reading, VOICES, part, verdict } from '../core/reading';
import { reader } from '../core/reader';
import { SPREADS } from '../core/spreads';
import type { Deck } from './decks';

/** The reading for the printer. It is not seen on the screen. */
export function Paper({ reading, deck, asked, note, when }: { reading: Reading; deck: Deck; asked: string; note: string; when: string }) {
  const spread = SPREADS[reading.spread]!, sum = reader(reading), votes = verdict(reading);
  return (
    <section className="paper" aria-hidden="true">
      <h1>{asked || spread.name}</h1>
      <p>ARCANON. {asked && `${spread.name}. `}{when}</p>
      {reading.cards.map((c, i) => {
        const p = part(reading, i);
        return (
          <article key={c.card}>
            <img src={deck.face(p.card)} alt="" className={(deck.dots ? 'dots' : '') + (p.down ? ' down' : '')} />
            <div><p>{p.place}</p><h2>{p.name}{p.down && ', upside down'}</h2><p>{p.words}</p></div>
          </article>
        );
      })}
      {votes && <h2>{votes}</h2>}
      {sum && <div className="last-word"><h2>{VOICES[reading.voice]}</h2><p>{sum.hello} {sum.first} {sum.second} {sum.adds} {CARDS[sum.card]}. {sum.words}</p></div>}
      {note && <div className="last-word"><h2>Your note</h2><p>{note}</p></div>}
      <p className="fun">arcanon.retroverse.studio. For fun: there is no scientific evidence that tarot works, and it predicts nothing.</p>
    </section>
  );
}
