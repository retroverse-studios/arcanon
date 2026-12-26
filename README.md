# ARCANON

A tarot table in the browser. Think of a question, shuffle, take your cards from the fan, and turn them over one at a time. Then a reader looks at them all together.

The shuffle is fair. The meaning belongs to the tradition, and there is no scientific evidence that tarot works. It is for fun, and nothing here predicts anything.

It grew out of [ARCANON for the Atari 2600](https://arcanon-2600.retroverse.studio/), and it is a sibling of [NUMERON](https://numeron.retroverse.studio/) and [ASTRON](https://astron.retroverse.studio/).

**[Sit down at the table](https://arcanon.retroverse.studio/)**

**Status, 2026-12-25:** the table and the welcome page are up. So is a pack of our own, all 78 cards, in the look of linocuts. You can use the cartridge's cards instead. The linocut pack is called Sideshow, and there are sheets of it to [print and cut out](public/print/). Lay your own cards out and the table will read them.

Readings can be saved, with the question and a note. They stay in the browser's own storage on that device. There is no server and no account.

![The 78 cards, in the look of linocuts](art/linocut.jpg)

## What it does

- All 78 cards, or just the 22 famous ones, some of them upside down if you like.
- Six spreads: one card, three, past, present and future, five, yes or no, and the ten-card Celtic Cross.
- Three readers, cheeky, warm and mysterious. When one has finished you can ask another about the same cards.
- A link that holds the whole reading. The QR code from the Atari cartridge carries the same digits, so a cartridge reading opens here too. The cards come after the # in the link, which a browser does not send to the web site, and your question is not in it.

[`BRIEF.md`](BRIEF.md) says what comes next.

## To run it

You need [Node](https://nodejs.org/) 20 or later and [pnpm](https://pnpm.io/).

```sh
pnpm install
pnpm dev        # then open the address it prints
pnpm test
pnpm site       # the welcome page and the table together, in site/
```

`src/core/` holds the rules, with nothing of the screen in them: the spreads, the shuffle, the readings, the reader and the links. `src/ui/` is the table, and `welcome/` is the page at the front door. `tools/paint.py` holds what each linocut shows, `art/picked.json` says which paintings were chosen, and `tools/pack.py` trims and frames them. `tools/words.py` brings the words over from the cartridge's own files, if `arcanon-2600` is in the folder beside this one.

## Earlier work

ARCANON has none of these programs' code, words or pictures. They came first, and [the cartridge's README](https://github.com/retroverse-studios/arcanon-2600#earlier-work) lists more.

- [**Arcana Observatory**](https://github.com/lubacareer/tarot) (MIT), [**TarotCaster**](https://github.com/alamahant/TarotCaster) (GPL 3), [**thetarot.online**](https://thetarot.online/) ([MIT](https://github.com/tomlarkworthy/lopebooks)), [**tarotAI**](https://github.com/Ivapol2005/tarotAI) (Apache 2.0), [**The Psykeon Tarot Journal**](https://github.com/PsykeonOfficial/psykeon-tarot-journal) (GPL 3) and [**Arcanite**](https://github.com/katelouie/arcanite) (MIT). Picking from a fan of the whole pack, and a link that holds the reading, are ideas from thetarot.online and Arcana Observatory.
- **The Celtic Cross** is laid out as A. E. Waite gave it in *The Pictorial Key to the Tarot*, 1910.
- **The scenes on the cards** follow the old ones, above all Pamela Colman Smith's of 1909. The drawings are new.

## Who made this, and how

ARCANON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

MIT licence. If you find a mistake, please [open an issue](https://github.com/retroverse-studios/arcanon/issues) or send a pull request.
