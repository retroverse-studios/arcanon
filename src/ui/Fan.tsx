import type { CSSProperties, KeyboardEvent, PointerEvent } from 'react';
import { useRef, useState } from 'react';
import type { Deck } from './decks';

/**
 * The whole pack, face down in a fan. Slide along it and one card lifts; let go,
 * or click, to take it. With the keyboard the arrows move and Enter takes.
 */
export function Fan({ n, gone, deck, onPick }: { n: number; gone: number[]; deck: Deck; onPick: (at: number) => void }) {
  const [at, setAt] = useState(Math.floor(n / 2)), box = useRef<HTMLDivElement>(null);
  const near = (want: number) => {
    for (let d = 0; d < n; d++) for (const i of [want - d, want + d]) if (i >= 0 && i < n && !gone.includes(i)) return i;
    return 0;
  };
  const step = (from: number, way: number) => {
    let i = from + way;
    while (i >= 0 && i < n && gone.includes(i)) i += way;
    return i >= 0 && i < n ? i : from;
  };
  const from = (e: PointerEvent) => {
    const r = box.current!.getBoundingClientRect(), pad = r.width * 0.06;
    return near(Math.round(((e.clientX - r.left - pad) / (r.width - 2 * pad)) * (n - 1)));
  };
  const here = near(at);
  const key = (e: KeyboardEvent) => {
    const go: Record<string, number> = { ArrowLeft: step(here, -1), ArrowRight: step(here, 1), PageDown: near(Math.max(0, here - 10)), PageUp: near(Math.min(n - 1, here + 10)), Home: near(0), End: near(n - 1) };
    if (e.key in go) setAt(go[e.key]!);
    else if (e.key === 'Enter' || e.key === ' ') onPick(here);
    else return;
    e.preventDefault();
  };
  return (
    <div className="fan" ref={box} role="slider" tabIndex={0} aria-label="The pack, face down. Arrow keys move along it, Enter takes a card" aria-valuemin={1} aria-valuemax={n} aria-valuenow={here + 1}
      aria-valuetext={`Card ${here + 1} of ${n}`} onKeyDown={key} onPointerDown={(e) => { box.current!.setPointerCapture(e.pointerId); setAt(from(e)); }} onPointerMove={(e) => setAt(from(e))}
      onPointerUp={(e) => { const i = from(e); setAt(i); onPick(i); }}>
      {Array.from({ length: n }, (_, i) => gone.includes(i) ? null : (
        <img key={i} src={deck.back} alt="" draggable={false} className={(i === here ? 'here' : '') + (deck.dots ? ' dots' : '')} style={{ '--t': (i / (n - 1)) * 2 - 1 } as CSSProperties} />
      ))}
    </div>
  );
}
