# ARCANON

A tarot table in the browser. Think of a question, shuffle, take your cards from the fan, and turn them over one at a time. Then a reader looks at them all together.

The shuffle is fair. The meaning belongs to the tradition, and there is no scientific evidence that tarot works. It is for fun, and nothing here predicts anything.

It grew out of [ARCANON for the Atari 2600](https://arcanon-2600.retroverse.studio/), and it is a sibling of [NUMERON](https://numeron.retroverse.studio/) and [ASTRON](https://astron.retroverse.studio/).

**[Sit down at the table](https://arcanon.retroverse.studio/)**

**Status, 2026-12-28:** the table and the welcome page are up. Each of the first three readers has a pack of their own, all 78 cards: Sideshow, in the look of linocuts, for the cheeky one, Kitchen Table, in storybook paint, for the warm one, and Small Hours, in gold ink on black, for the mysterious one. You can use any pack with any reader, or the cartridge's cards instead. There are sheets of all three to [print and cut out](public/print/). Lay your own cards out and the table will read them. There is a [beginner's book](https://arcanon.retroverse.studio/app/arcanon-book.pdf) to download: 200 pages, with every painting facing its words.

Readings can be saved, with the question and a note. They stay in the browser's own storage on that device. There is no server and no account.

![Sideshow: the 78 cards, in the look of linocuts](art/linocut.jpg)

![Kitchen Table: the 78 cards, in storybook paint](art/kitchen-table.jpg)

![Small Hours: the 78 cards, in gold ink on black](art/small-hours.jpg)

## What it does

- All 78 cards, or just the 22 famous ones, some of them upside down if you like.
- Six spreads: one card, three, past, present and future, five, yes or no, and the ten-card Celtic Cross.
- Fourteen readers. Cheeky, warm and mysterious came from the cartridge. The librarian gives the plain meanings with no jokes. The other ten are the voices of NUMERON and ASTRON, a pirate captain and a loving grandmother among them. When one has finished you can ask another about the same cards.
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

`src/core/` holds the rules, with nothing of the screen in them: the spreads, the shuffle, the readings, the reader and the links. `src/ui/` is the table, and `welcome/` is the page at the front door. `tools/paint.py` holds what each card shows and the look of each pack, `art/picked.json` says which paintings were chosen, and `tools/pack.py` trims and frames them. The newer readers are text files in `src/core/readers`, one line for each thing they might say. `tools/readers.py` painted their portraits. `tools/words.py` brings the words over from the cartridge's own files, if `arcanon-2600` is in the folder beside this one. The longer words about each card are in [`words/cards.txt`](words/cards.txt), and `python3 tools/book.py` makes the book from them. It stops if a page does not fit, if any of a card's words are missing, or if a page number in the text is wrong. It needs the paintings as they came, which are too big for this repository.

## Earlier work

ARCANON has none of these programs' code, words or pictures. They came first, and [the cartridge's README](https://github.com/retroverse-studios/arcanon-2600#earlier-work) lists more.

- [**Arcana Observatory**](https://github.com/lubacareer/tarot) (MIT), [**TarotCaster**](https://github.com/alamahant/TarotCaster) (GPL 3), [**thetarot.online**](https://thetarot.online/) ([MIT](https://github.com/tomlarkworthy/lopebooks)), [**tarotAI**](https://github.com/Ivapol2005/tarotAI) (Apache 2.0), [**The Psykeon Tarot Journal**](https://github.com/PsykeonOfficial/psykeon-tarot-journal) (GPL 3) and [**Arcanite**](https://github.com/katelouie/arcanite) (MIT). Picking from a fan of the whole pack, and a link that holds the reading, are ideas from thetarot.online and Arcana Observatory.
- **The Celtic Cross** is laid out as A. E. Waite gave it in *The Pictorial Key to the Tarot*, 1910.
- **The scenes on the cards** follow the old ones, above all Pamela Colman Smith's of 1909. The drawings are new.

## Who made this, and how

ARCANON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

The code is under the MIT licence ([`LICENSE`](LICENSE)). The words, the pictures and the book are under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)). If you find a mistake, please [open an issue](https://github.com/retroverse-studios/arcanon/issues) or send a pull request.
