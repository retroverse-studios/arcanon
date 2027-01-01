import { useCallback, useEffect, useRef, useState } from 'react';
import type { Dealt, Reading } from '../core/reading';
import { CARDS, VOICES, fromDigits, part, toDigits, verdict } from '../core/reading';
import { reader } from '../core/reader';
import { ASKED, NOTE, type Saved, put, read } from '../core/shelf';
import { shuffle } from '../core/shuffle';
import { SPREADS } from '../core/spreads';
import { Board, ask } from './Board';
import { DECKS, deckFor, portrait, saveDeck, small, savedDeck } from './decks';
import { Fan } from './Fan';
import { Own } from './Own';
import { Paper } from './Paper';
import { Shelf, day } from './Shelf';
import { Sit, type Wishes } from './Sit';

type Stage = 'sit' | 'own' | 'shuffle' | 'pick' | 'read';
const shelf = (): Saved[] => { try { return read(localStorage); } catch { return []; } };
const FRESH: Wishes = { asked: '', spread: 1, voice: 0, all: true, turned: true, deck: savedDeck() };

export function App() {
  const [stage, setStage] = useState<Stage>('sit'), [wishes, setWishes] = useState(FRESH);
  const [pack, setPack] = useState<Dealt[]>([]), [gone, setGone] = useState<number[]>([]);
  const [cards, setCards] = useState<Dealt[]>([]), [turned, setTurned] = useState<boolean[]>([]);
  const [chosen, setChosen] = useState<number | null>(null), [told, setTold] = useState(false);
  const [holding, setHolding] = useState(false), [note, setNote] = useState('');
  const [list, setList] = useState(shelf), [kept, setKept] = useState<Saved | null>(null), [mine, setMine] = useState(''), [word, setWord] = useState('');
  const deck = deckFor(wishes.deck, wishes.voice), spread = SPREADS[wishes.spread]!, panel = useRef<HTMLDivElement>(null);
  const reading: Reading = { spread: wishes.spread, voice: wishes.voice, cards };

  // A link, from another browser or the cartridge's QR code: the cards are on the table, face up.
  const lay = useCallback((text: string, own: Saved | null) => {
    const r = fromDigits(text);
    if (!r) { setNote('That link does not hold a reading this table knows.'); return; }
    setNote('');
    setWishes((w) => ({ ...w, asked: own?.asked ?? '', spread: r.spread, voice: r.voice }));
    setKept(own); setMine(own?.note ?? ''); setWord('');
    setCards(r.cards);
    setTurned(r.cards.map(() => true));
    setChosen(0);
    setTold(true);
    setStage('read');
    scrollTo(0, 0);
  }, []);
  const open = useCallback(() => {
    const text = location.hash.slice(1);
    if (text) lay(text, shelf().find((r) => r.cards === text) ?? null);
  }, [lay]);
  useEffect(() => { open(); addEventListener('hashchange', open); return () => removeEventListener('hashchange', open); }, [open]);

  const again = () => {
    history.replaceState(null, '', location.pathname + location.search);
    setCards([]); setTurned([]); setGone([]); setChosen(null); setTold(false); setNote(''); setKept(null); setMine(''); setWord('');
    setWishes((w) => ({ ...w, asked: '' }));
    setStage('sit');
    scrollTo(0, 0);
  };
  const letGo = () => {                             // the dice are rolled here, not while the cards move
    if (!holding) return;
    setHolding(false);
    setPack(shuffle(wishes.all ? 78 : 22, wishes.turned));
    setGone([]);
    setStage('pick');
  };
  const pick = (at: number) => {
    if (gone.includes(at) || cards.length >= spread.places.length) return;
    const now = [...cards, pack[at]!];
    setGone([...gone, at]);
    setCards(now);
    if (now.length === spread.places.length) { setTurned(now.map(() => false)); setStage('read'); }
  };
  const turn = (i: number) => {
    setTurned((t) => t.map((v, k) => v || k === i));
    setChosen(i);
    if (matchMedia('(max-width: 60rem)').matches) requestAnimationFrame(() => panel.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }));
  };
  const next = turned.findIndex((v) => !v), done = stage === 'read' && next < 0;
  const link = async () => {
    history.replaceState(null, '', '#' + toDigits(reading));
    try { await navigator.clipboard.writeText(location.href); setNote('The link is copied. It holds the cards and the reader, and not your question.'); }
    catch { setNote('The link is in the address bar. It holds the cards and the reader, and not your question.'); }
  };
  const save = () => {
    try {
      setKept(put(localStorage, { id: kept?.id ?? null, cards: toDigits(reading), asked: wishes.asked, note: mine }));
      setList(shelf());
      setWord('Saved in this browser.');
    } catch { setWord('This browser will not store anything for this page, so it cannot be saved. You can still print it, or copy a link.'); }
  };
  const p = chosen === null ? null : part(reading, chosen), sum = done && told ? reader(reading) : null, votes = done ? verdict(reading) : null;

  return (
    <>
      <header><button type="button" className="brand" onClick={again} aria-label="ARCANON: start again">ARCANON</button>
        {stage !== 'sit' && <p>{wishes.asked || spread.name}</p>}
        {stage === 'sit' && <a href="#readings" onClick={(e) => { e.preventDefault(); document.getElementById('readings')?.scrollIntoView({ behavior: 'smooth' }); }}>Your readings{list.length > 0 && ` (${list.length})`}</a>}
      </header>
      <main data-stage={stage}>
        {note && <p className="note" role="status">{note}</p>}
        {stage === 'sit' && <Sit wishes={wishes} onChange={(w) => { if (w.deck !== wishes.deck) saveDeck(w.deck); setWishes(w); }} onReady={() => { setNote(''); setStage('shuffle'); }} onOwn={() => { setNote(''); setStage('own'); scrollTo(0, 0); }} />}
        {stage === 'own' && <Own spread={wishes.spread} onRead={(c) => { const { asked } = wishes; lay(toDigits({ ...reading, cards: c }), null); setWishes((w) => ({ ...w, asked })); }} />}
        {stage === 'sit' && <Shelf list={list} deck={(voice) => deckFor(wishes.deck, voice)} onList={setList} onOpen={(r) => lay(r.cards, r)} />}
        {stage === 'shuffle' && (
          <section className="shuffle">
            <img className="opposite" src={portrait(wishes.voice)} alt="" />
            <h1>{wishes.spread === 3 ? 'Ask it so that yes or no will do' : 'Think of your question'}</h1>
            <button type="button" className={'pile' + (holding ? ' holding' : '')} autoFocus
              onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); setHolding(true); }} onPointerUp={letGo} onPointerCancel={() => setHolding(false)}
              onKeyDown={(e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); setHolding(true); } }} onKeyUp={(e) => { if (e.key === ' ' || e.key === 'Enter') letGo(); }} onContextMenu={(e) => e.preventDefault()}>
              <span className="heap" aria-hidden="true">{Array.from({ length: 7 }, (_, i) => <img key={i} src={deck.back} alt="" draggable={false} className={deck.dots ? 'dots' : ''} />)}</span>
              <span className="how">{holding ? 'Let go when you are ready' : 'Hold to shuffle'}</span>
            </button>
          </section>
        )}
        {(stage === 'pick' || stage === 'read') && (
          <div className="table">
            <Board spread={spread} deck={deck} cards={cards} turned={turned} picking={stage === 'pick'} chosen={chosen} onCard={turn} />
            {stage === 'pick' ? (
              <section className="picking">
                <h1 aria-live="polite">{ask(spread.places[cards.length]!)}</h1>
                <p>Take any card. {cards.length + 1} of {spread.places.length}</p>
                <Fan n={pack.length} gone={gone} deck={deck} onPick={pick} />
              </section>
            ) : (
              <section className="telling" ref={panel}>
                <div aria-live="polite">
                  {p && chosen !== null ? (
                    <article className="said" key={chosen}>
                      <img src={deck.face(p.card)} alt="" className={(deck.dots ? 'dots' : '') + (p.down ? ' down' : '')} />
                      <div>
                        <p className="place">{p.place}</p>
                        <h1>{p.name}</h1>
                        {p.down && <p className="also">Upside down</p>}
                        <p className="words">{p.words}</p>
                      </div>
                    </article>
                  ) : <h1>Your cards are down</h1>}
                  {votes && <p className="verdict">{votes}</p>}
                </div>
                {!done && <button type="button" className="go" onClick={() => turn(next)}>Turn over: {ask(spread.places[next]!)}</button>}
                {done && spread.reader && !told && <button type="button" className="go" onClick={() => setTold(true)}>Hear the reader out</button>}
                {sum && (
                  <article className="reader" key={wishes.voice} aria-live="polite">
                    <img className="face" src={portrait(wishes.voice)} alt="" />
                    <p>{sum.hello}</p>
                    <p>{sum.first}</p>
                    <p>{sum.second}</p>
                    <div className="sum">
                      <img src={deck.face(sum.card)} alt="" className={deck.dots ? 'dots' : ''} />
                      <p>{sum.adds} <strong>{CARDS[sum.card]}</strong>. {sum.words}</p>
                    </div>
                  </article>
                )}
                {sum && (
                  <div className="ask faces" role="group" aria-labelledby="another">
                    <p id="another">Ask another reader</p>
                    {VOICES.map((v, i) => <button key={v} type="button" aria-label={v} title={v} aria-pressed={i === wishes.voice} onClick={() => { setWishes({ ...wishes, voice: i }); if (location.hash) history.replaceState(null, '', '#' + toDigits({ ...reading, voice: i })); }}><img src={small(i)} alt="" width={144} height={144} /></button>)}
                  </div>
                )}
                {done && (told || !spread.reader) && (
                  <form className="keep" onSubmit={(e) => { e.preventDefault(); save(); }}>
                    <h2>Keep this reading</h2>
                    <label>What did you ask?<input value={wishes.asked} maxLength={ASKED} autoComplete="off" placeholder="Only if you want to write it down" onChange={(e) => { setWishes({ ...wishes, asked: e.target.value }); setWord(''); }} /></label>
                    <label>A note to yourself<textarea value={mine} maxLength={NOTE} rows={3} onChange={(e) => { setMine(e.target.value); setWord(''); }} /></label>
                    <div className="after"><button className="go">{kept ? 'Save the changes' : 'Save'}</button><button type="button" onClick={() => print()}>Print</button></div>
                    <p role="status">{word || (kept ? `Saved on ${day(kept.saved)}.` : 'It is kept in this browser, on this device, and nowhere else.')}</p>
                  </form>
                )}
                {done && (
                  <div className="ask" role="group" aria-labelledby="same">
                    <p id="same">The same cards in another pack</p>
                    {DECKS.map((d) => <button key={d.id} type="button" aria-pressed={d.id === deck.id} onClick={() => { saveDeck(d.id); setWishes({ ...wishes, deck: d.id }); }}>{d.name}</button>)}
                  </div>
                )}
                {done && <div className="after"><button type="button" onClick={link}>Copy a link</button><button type="button" onClick={again}>Shuffle again</button></div>}
              </section>
            )}
          </div>
        )}
      </main>
      {done && <Paper reading={reading} deck={deck} asked={wishes.asked} note={mine} when={day(kept?.saved ?? new Date().toISOString())} />}
      <footer>
        <p>The shuffle is fair. The meaning belongs to the tradition, and there is no scientific evidence that tarot works. It is for fun, and nothing here predicts anything. Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/arcanon/issues">tell us</a>.</p>
        <p>Made by <a href="https://retroverse.studio/">RetroVerse Studios</a> with the help of generative AI models: <a href="https://github.com/retroverse-studios/arcanon/blob/main/AI-USE.md">how</a>. There is a small <a href="https://arcanon-2600.retroverse.studio/">ARCANON for the Atari 2600</a> too.</p>
      </footer>
    </>
  );
}
