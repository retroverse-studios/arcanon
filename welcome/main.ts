import '@fontsource/marcellus/400.css';
import '@fontsource/alegreya-sans/400.css';
import '@fontsource/alegreya-sans/700.css';
import { sumUp } from '../src/core/reader';
import type { Dealt, Reading } from '../src/core/reading';
import { READERS } from '../src/core/readers';
import { CARDS, VOICES, part, toDigits } from '../src/core/reading';
import { below, shuffle } from '../src/core/shuffle';
import { ORDER, SPREADS } from '../src/core/spreads';
import { DECKS, type Deck, deckFor } from '../src/ui/decks';
import './style.css';

/* The welcome page. It deals with the table's own shuffle, and says the table's own words. */
const by = (id: string) => document.getElementById(id)!;
const two = (n: number) => String(n).padStart(2, '0');
const PACKS = DECKS.filter((d) => d.readers.length), own = (voice: number) => deckFor('', voice);
const face = (d: Deck, n: number | 'back', small = false) => `app/cards/${d.id}/${small ? 'small/' : ''}card-${n === 'back' ? n : two(n)}.webp`;
const THREE = 1;

function make<K extends keyof HTMLElementTagNameMap>(tag: K, props: Partial<HTMLElementTagNameMap[K]> = {}, ...kids: (Node | string)[]) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...kids);
  return e;
}
const say = (where: HTMLElement, ...lines: (Node | string)[]) => where.replaceChildren(...lines);
const title = (c: Dealt) => CARDS[c.card] + (c.down ? ', upside down' : '');

/* three cards on the reader's own table */
const dealt = by('dealt'), spoken = by('spoken'), go = by('go') as HTMLAnchorElement, again = by('again') as HTMLButtonElement;
function deal() {
  const reading: Reading = { spread: THREE, voice: below(VOICES.length), cards: shuffle(CARDS.length, true).slice(0, 3) }, deck = own(reading.voice);
  let left = 3;
  dealt.replaceChildren(...reading.cards.map((c, i) => {
    const p = part(reading, i), front = make('img', { className: 'face' + (c.down ? ' down' : ''), alt: '', src: face(deck, c.card), draggable: false });
    const card = make('button', { type: 'button', className: 'card', ariaLabel: 'Turn a card' }, make('span', { className: 'turn' }, make('img', { className: 'back', alt: '', src: face(deck, 'back'), draggable: false }), front));
    card.style.setProperty('--i', String(i));
    card.onclick = () => {
      if (!card.classList.contains('up')) {
        card.classList.add('up');
        card.ariaLabel = `${p.place}: ${title(c)}`;
        left--;
      }
      const lines: Node[] = [make('p', { className: 'where' }, `${p.place}. ${title(c)}`), make('p', { className: 'big' }, p.words)];
      if (!left) {
        const s = sumUp(reading.cards, reading.voice);
        lines.push(make('p', {}, `${s.first} ${s.second}`));
        go.href = 'app/#' + toDigits(reading);
        go.textContent = 'See the whole reading';
        again.hidden = false;
      }
      say(spoken, ...lines);
    };
    return card;
  }));
}
again.onclick = () => {
  deal();
  again.hidden = true;
  go.href = 'app/';
  go.textContent = 'Sit down at the table';
  say(spoken, make('p', { className: 'big' }, 'Think of another question.'));
  (dealt.firstElementChild as HTMLElement).focus();
};
deal();

/* the pack, drifting past until somebody takes hold of it */
const strip = by('strip'), heard = by('heard'), prints = by('prints');
let shown = PACKS[0]!;
const hear = (n: number) => say(heard, make('b', {}, CARDS[n]!), ' ' + part({ spread: 0, voice: 0, cards: [{ card: n, down: false }] }, 0).words);
strip.append(...CARDS.map((name, n) => {
  const b = make('button', { type: 'button', ariaLabel: name }, make('img', { src: face(shown, n, true), alt: '', loading: 'lazy', width: 240, height: 354, draggable: false }));
  b.onclick = () => {
    strip.querySelector('.held')?.classList.remove('held');
    b.classList.add('held');
    drifting = false;
    hear(n);
  };
  return b;
}));
const choose = by('choose');
function show(d: Deck) {
  shown = d;
  strip.querySelectorAll('img').forEach((img, n) => { img.src = face(d, n, true); });
  for (const b of choose.children) b.ariaPressed = String(b.id === 'pack-' + d.id);
  const file = d.print.split('/').pop()!, sheet = (size: string, name: string) => make('a', { href: `app/print/${file}-${size}.pdf` }, name);
  say(prints, `Print the ${d.name} pack and cut it out: `, sheet('a4', 'A4'), ' or ', sheet('letter', 'US Letter'), ' (PDF). Lay out your own cards, and the table will read those too.');
}
choose.append(...PACKS.map((d) => {
  const b = make('button', { type: 'button', id: 'pack-' + d.id }, make('b', {}, d.name), d.about);
  b.onclick = () => show(d);
  return b;
}));
show(shown);
let drifting = !matchMedia('(prefers-reduced-motion: reduce)').matches, seen = false, at = 0, last = 0;
new IntersectionObserver(([e]) => { seen = e!.isIntersecting; if (seen) { last = 0; at = strip.scrollLeft; requestAnimationFrame(drift); } }).observe(strip);
for (const e of ['pointerdown', 'wheel', 'keydown', 'focusin']) strip.addEventListener(e, () => { drifting = false; }, { passive: true });
function drift(now: number) {
  if (!seen || !drifting) return;
  if (last && !strip.matches(':hover')) strip.scrollLeft = at += Math.min(50, now - last) * 0.028;
  last = now;
  requestAnimationFrame(drift);
}
hear(0);

/* what three of the readers make of the same cards */
const three = by('three'), who = (id: string) => READERS.findIndex((r) => r.id === id);
function compare(cards: Dealt[], trio: number[]) {
  trio.forEach((v, i) => {
    const s = sumUp(cards, v), f = three.children[i]!;
    (f.firstElementChild as HTMLImageElement).src = `app/art/${READERS[v]!.id}.webp`;
    f.querySelector('figcaption')!.textContent = READERS[v]!.name;
    f.querySelector('.sample')!.replaceChildren(...cards.map((c) => make('img', { src: face(own(v), c.card, true), alt: title(c), className: c.down ? 'down' : '', width: 240, height: 354 })));
    f.querySelector('blockquote')!.replaceChildren(make('p', {}, s.hello), make('p', {}, s.first), make('p', {}, s.second));
  });
}
three.append(...[0, 1, 2].map(() => make('figure', {}, make('img', { alt: '', width: 720, height: 720, loading: 'lazy' }), make('figcaption'), make('div', { className: 'sample' }), make('blockquote'))));
let queue = READERS.map((_, i) => i).filter((i) => i && i !== who('pirate') && i !== who('grandma'));          // everybody gets a turn before anybody has two
by('other').onclick = () => {
  if (queue.length < 3) queue = READERS.map((_, i) => i);
  compare(shuffle(CARDS.length, true).slice(0, 3), [0, 1, 2].map(() => queue.splice(below(queue.length), 1)[0]!));
};
compare([{ card: 17, down: false }, { card: 38, down: true }, { card: 34, down: false }], [0, who('pirate'), who('grandma')]);

/* the six spreads, as small tables */
by('spreads').append(...ORDER.map((id) => {
  const s = SPREADS[id]!, top = Math.min(...s.places.map((p) => p.y));
  const mini = make('div', { className: 'mini', ariaHidden: 'true' }, ...s.places.map((p, i) => {
    const e = make('i', { className: p.across ? 'across' : '' });
    e.style.cssText = `--x:${p.x};--y:${p.y - top};--n:${i}`;
    return e;
  }));
  mini.style.cssText = `--cols:${Math.max(...s.places.map((p) => p.x)) + 1};--rows:${Math.max(...s.places.map((p) => p.y)) - top + 1}`;
  return make('div', {}, mini, make('h3', {}, s.name), make('p', {}, s.about));
}));
