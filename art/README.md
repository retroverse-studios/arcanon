# The art

The cards in `public/cards/cartridge/` are the Atari cartridge's own, drawn by a program: see [its art](https://github.com/retroverse-studios/arcanon-2600/tree/main/art).

## The linocut pack

Painted from 2026-12-25 with `flux-2-klein-4b` through `limn`. What each card shows is in [`tools/paint.py`](../tools/paint.py), and `picked.json` gives the seed of the painting that was chosen for each. `tools/sheets.py` lays the pack out to print. The pictures as painted are too large to keep here. `tools/pack.py` trims their paper edges and gives them all one frame. A seed with an m after it was mended by `tools/mend.py`.

The welcome page's pictures are cut by `tools/welcome.py`: the tent (seed 11), the caravan (6), and the cheeky (4), warm (3) and mysterious (4) readers.

**What went wrong:** one line of the prompt said what people wear, and the model took it as an order for people. Seven of them stood under the Wheel of Fortune. The line is gone. Counting is as hard as expected: the first Nine of Cups had seven cups, and a boy was given three arms to reach the fourth cup.

## Kitchen Table and Small Hours

Painted on 2026-12-26 with the same model and the same scenes, in two more looks: storybook paint and gold ink on black. Their words are in `LOOKS` in [`tools/paint.py`](../tools/paint.py), and both are in `picked.json`. The samples the looks were chosen from are in `trials/readers.jpg`.

**What went wrong:** "a brick red tunic" was painted with bricks on it, so it is rust red now. "Lamplight" brought a street lamp. Asked for more and more careful counts, the model gave the Eight of Cups six cups five times out of five. Black turned out to be the kindest ground to mend on, because a cup can be cut out by its brightness alone.

Kitchen Table's Devil was painted again on 2026-12-28 (seed 101). His two guests had looked like children, so the words now ask for an old couple.

## Trials for a painted pack

Three cards in three looks, side by side in `trials/looks.jpg`. Painted on 2026-12-25 with `flux-2-klein-4b` through `limn`, at 832 by 1216, and picked from two of each. The seeds, in the order Fool, Star, Three of Cups: gouache 11, 12, 11; linocut 11, 12, 12; cut paper 11, 11, 12.

**The scenes**

- **The Fool:** A cheerful young traveller in a feathered cap and a coral tunic, a small bundle on a stick over one shoulder, strides off the edge of a tall cliff while looking up at the sky, exactly one small white dog tugging at the back of the tunic, huge golden sun low behind, sea of cloud far below.
- **The Star:** A person kneels at the edge of a still pool at night, seen from the side, wearing a long simple robe, pouring water from two jugs, one jug into the pool and one onto the grass, one enormous eight-pointed golden star overhead with seven small stars around it, hills on the horizon.
- **Three of Cups:** Three friends of different ages dance in a ring in an orchard at harvest, each holding up one golden cup, exactly three cups in the picture, the three cups meeting in the middle above their heads, pumpkins and grapes at their feet, evening sky.

**The looks**

- **Gouache:** Painted 1980s video game box art, gouache on board, visible brush strokes, dramatic cinematic light, deep violet and warm gold palette with coral accents.
- **Linocut:** Hand-pulled linocut print, bold carved lines and gouge marks, flat inks in only five colours: deep violet, midnight blue, warm gold, coral red and cream paper, slight misregistration.
- **Cut paper:** Layered cut-paper theatre, many sheets of coloured card with soft shadows between them, lit from behind by a warm lamp, deep violet night colours with gold and coral, handmade, tactile.

Each prompt ended: Tall upright picture filling the whole frame, one clear scene, simple strong shapes that read at a small size, no border, no text, no letters, no numbers.

**What went wrong:** the Star has one jug and not two in all six. One Three of Cups had two cups. The linocuts put a paper edge round the picture, which could be trimmed or kept.
