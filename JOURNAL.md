# ARCANON: the journal

How the big ARCANON came about: what was asked for, what was built, what was sent back, and what went wrong.

## 2026-12-25: the first table

**Where it came from.** The Atari cartridge was finished the same day. All along, ideas too big for it had been put aside in its brief: the Celtic Cross, more pictures, a painted pack. Michael asked, "Shall we start on the big web app version? Can we reuse any existing open source versions?"

**What could be reused.** Six open-source tarot programs were looked at again. Three have a licence that would allow it, but two of those are in Dart and Python. Most of what was wanted was in the family already: the cartridge's words and rules, and NUMERON's way of building a web app. So the code is new, and the older programs are credited for their ideas.

**Our own cards.** Michael asked whether an image model could make original ones. Trials began the same evening.

**What was built.** The rules came first, checked against the cartridge's own Python on 600 readings, so that a code from the television opens here and says the same. Then the table: a question, a spread, a pile to hold while it shuffles, the whole pack in a fan to pick from, and cards that turn over.

- The Celtic Cross's last card is "what will come" in Waite's book. Nothing here predicts, so it is something to take away.
- With ten cards, two court cards is about what you would expect, and the reader remarked on them nearly every time. It waits for four now.
- In the first try the Celtic Cross was so tall that it pushed the fan off the bottom of the screen. The names of the places are left off while you pick.

**Three looks.** The trial cards were the Fool, the Star and the Three of Cups, in gouache, linocut and cut paper. The last was there to see whether the model could count. It could, mostly: of six, one had two cups. The Star was asked for with two jugs and got one, every time.

**On the web the same evening.** Michael set up the address. The first check on GitHub failed, only because the shuffle's test asked for its dice one at a time and ran out of time there. They come 256 at a time now.
