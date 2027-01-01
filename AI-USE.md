# How AI was used

ARCANON is made with the help of generative AI models. This page says what they did, what I did, and how the work is checked. It covers the work up to 2027-01-01: the table, the welcome page, saved readings, three packs of cards and the beginner's book.

## What generative AI models did

- **The brief.** Wrote [`BRIEF.md`](BRIEF.md), from what I asked for and from the notes kept with the Atari cartridge.
- **The code.** Wrote the rules, the shuffle and the web page.
- **The words.** Wrote the 780 readings and the three readers' lines, for the cartridge first. They are used here as they are. It also wrote 98 lines each for the eleven readers who came later.
- **The beginner's book.** Wrote it: the longer words about each card, in [`words/cards.txt`](words/cards.txt), and the other pages and the program that lays them out, in [`tools/book.py`](tools/book.py).
- **The pictures.** Drew the 78 cards, as shapes and dots in a Python program, for the cartridge.
- **The three packs.** Wrote what each card shows, and an image model painted them. The words it was given are in [`tools/paint.py`](tools/paint.py). One pack looks like linocuts and one like gold ink, and no lino was cut and no ink was used. The trials, in three looks, are in [`art/README.md`](art/README.md).
- **The welcome page.** Wrote it, and an image model painted the tent, the caravan and the portraits of all fourteen readers.
- **The tests.** Wrote them, and ran them.

## What I did

I asked for a bigger web version of the cartridge, as NUMERON and ASTRON have, for the Celtic Cross to be saved for it, and for a reading that feels like a visit to a reader. I found some of the earlier programs, and asked for their ideas to be looked at. I asked for original cards, painted with an image model, and for this project to be public from its first day. I chose the linocut look from the three on trial, asked for a pack for each reader, and chose storybook paint and gold ink for the other two. I sent the first front page back as boring. I asked for a beginner's book of the cards and their meanings, and questioned a plan for three books, one to a pack. There is one, with all three packs in it. I asked for the voices of NUMERON and ASTRON in every big version.

I am not an expert on tarot or on web pages.

## What AI did not make

- **The tools:** [React](https://react.dev/), [Vite](https://vite.dev/), [Vitest](https://vitest.dev/) and TypeScript. The lettering is Marcellus and Alegreya Sans, from Google Fonts.
- **The tarot.** The cards are centuries old. The Celtic Cross is A. E. Waite's, and the best-known pictures are Pamela Colman Smith's of 1909.

## How the work is checked

- I check the work by using it. I do not review the code line by line; the automated checks below do that job.
- Every painted card is looked at before it goes in, and its cups, wands, swords or coins are counted. A model did the first counting. Cards that fail are painted again, or mended by a small program, [`tools/mend.py`](tools/mend.py), that covers a coin too many or copies a cup that is missing. 14 were mended in Sideshow, 12 in Kitchen Table and 21 in Small Hours. A program lays them out on sheets to print.
- The program that makes the book stops if a page does not fit, if any of a card's words are missing from its page, or if a page number in the text is wrong. A model compared the words with all three paintings of every card, and looked at pictures of the pages.
- `pnpm test` compares 600 readings, and what the reader says of them, with the cartridge's own Python. It checks the links both ways, that every card has words for every place, and that a shuffle puts every card in every place as often as any other.
- `node tests/look.mjs OUT`, after `pnpm site`, plays the welcome page and the table in Chrome in a wide window and a phone's. It asks all fourteen readers about the same cards, opens their links, and saves a reading.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/arcanon/issues) or send a pull request.

## The history

Commits made with a model carry a co-author line.
