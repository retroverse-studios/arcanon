"""The beginner's book: how to read tarot cards, and all 78 of them, each painting facing its words.

    python3 tools/book.py [--keep]      writes public/arcanon-book.pdf (200 pages of A5) and public/art/book.webp

The words about the cards are in words/cards.txt, the thing to do is the cartridge's own line in src/core/words.json,
and the rest are here. It needs the paintings as they came, in art/raw/, and Pillow, numpy, pypdf, Chrome (set CHROME to
its path if it is elsewhere), pdftotext, pdftoppm, and `pnpm install` for the fonts.
It fails if a page does not fit, if a card's words are not all on its page, or if a page number in the text is wrong.
"""
import base64, html, io, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image
from pypdf import PdfReader, PdfWriter

import pack

ROOT = pack.HERE
OUT = os.path.join(ROOT, "public", "arcanon-book.pdf")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
WORDS = json.load(open(os.path.join(ROOT, "src", "core", "words.json"), encoding="utf8"))
NAMES = WORDS["cards"]
SAYS = lambda n, kind, down=0: WORDS["words"][n][down][kind].strip() + "."      # what the table says: is, snag, help, try, was
PICKED = json.load(open(pack.PICKED))
PAGES = 200
SUITS = [("major", "The big ones", range(0, 22)), ("wands", "Wands", range(22, 36)), ("cups", "Cups", range(36, 50)), ("swords", "Swords", range(50, 64)), ("coins", "Pentacles", range(64, 78))]
SUIT = lambda n: 0 if n < 22 else (n - 22) // 14 + 1
PAGE = lambda n: 27 + 2 * n + 2 * SUIT(n)    # where the words of a card are. Its painting is on the page before, facing them
OPEN = lambda s: PAGE(SUITS[s][2][0]) - 3    # a suit begins with two pages of its own
# the pages that the text sends people to
AT = {"start": 3, "pack": 4, "suits": 5, "numbers": 6, "people": 7, "look": 8, "down": 9, "ask": 10, "first": 11, "stuck": 12, "three": 13, "time": 14, "five": 15, "whole": 16, "table": 18, "yes": 19, "ten": 20,
      "hard": 22, "others": 23, "short": 190, "old": 193, "works": 195, "games": 196, "own": 197}


def cards():
    """words/cards.txt, as a list of 78."""
    out = []
    for block in re.split(r"^# ", open(os.path.join(ROOT, "words", "cards.txt"), encoding="utf8").read(), flags=re.M)[1:]:
        name, *lines = block.strip().split("\n")
        c = {"name": name, **dict(re.split(r":\s+", line, maxsplit=1) for line in lines)}
        c["turned"] = "asked down" in c
        c["q"], c["a"] = c.pop("asked down" if c["turned"] else "asked").split(" | ")
        c["key"] = c.pop("short").split(" | ")
        assert set(c) == {"name", "means", "look", "up", "down", "turned", "q", "a", "key", "apart"} and len(c["key"]) == 2, name
        c["tries"] = SAYS(len(out), 3)
        out.append(c)
    assert [c["name"] for c in out] == NAMES
    return out


CARDS = cards()


def esc(t):
    """Straight quotes in the files, printers' quotes on the page."""
    return html.escape(re.sub(r'(^|[\s(])"', r"\1“", t).replace('"', "”").replace("'", "’"), quote=False)


def data(b, kind):
    return f"data:{kind};base64," + base64.b64encode(b).decode()


def painting(name, n, wide, quality=80):
    """A painting without its frame, from the file as it was painted."""
    path = os.path.join(pack.raw(name), f"{n if n == 'back' else f'{n:02d}'}-{PICKED[name][str(n)]}.png")
    im = pack.card(path, n == "back", 1.33, 0, grow=pack.GROW[name])
    if wide < im.width:
        im = im.resize((wide, round(wide * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=quality, optimize=True)
    return data(b.getvalue(), "image/jpeg")


def paintings():
    jobs = [("kitchen", n, 692, 74) for n in [*range(78), "back"]] + [("small", n, 170, 82) for n in range(78)] + [(p, n, 300, 74) for p in ("linocut", "hours") for n in range(78)]
    with ThreadPoolExecutor(6) as many:
        return dict(zip([j[:2] for j in jobs], many.map(lambda j: painting("kitchen" if j[0] == "small" else j[0], *j[1:]), jobs)))


pic = lambda n, down=False: f'<b class="c c{n}{" down" if down else ""}"></b>'       # a small card. The picture is in the style, once
see = lambda i, text: f'<a href="#{i}">{text}</a>, page {AT[i]}'
link = lambda n: f'<a href="#c{n}">{NAMES[n]}</a>'
row = lambda *ns: '<div class="row">' + "".join(pic(*(n if isinstance(n, tuple) else (n,))) for n in ns) + "</div>"
CARD = {name: n for n, name in enumerate(NAMES)}


def card(n, art):
    c, suit = CARDS[n], SUITS[SUIT(n)][0]
    label = f"<small>{n}</small> " if n < 22 else ""
    turned = " <i>(it came up upside down)</i>" if c["turned"] else ""
    return f"""<section class="plate {suit}"><img src="{art['kitchen', n]}" alt="{esc(c['name'])}"></section>
<section class="card {suit}" id="c{n}"><h2>{label}{c['name']}</h2><p class="means">{esc(c['means'])}</p>
<div class="look"><div><h3>In the picture</h3><p>{esc(c['look'])}</p></div><figure><img src="{art['linocut', n]}" alt="The same card in Sideshow">Sideshow</figure><figure><img src="{art['hours', n]}" alt="The same card in Small Hours">Small Hours</figure></div>
<h3>The right way up</h3><p>{esc(c['up'])}</p><h3>Upside down</h3><p>{esc(c['down'])}</p>
<div class="asked"><p><b>{esc(c['q'])}</b>{turned}</p><p>{esc(c['a'])}</p></div>
<p class="apart"><span>Easily mixed up.</span> {esc(c['apart'])}</p><p class="apart"><span>If you want something to do:</span> {esc(c['tries'])}</p></section>"""


STORY = [
    ("The Fool goes for a walk", """<p>The 22 have a number each and they like to be told in order. It makes a story, and a story is easier to remember than a list. People call it the Fool’s journey.</p>
<p><b>The Fool</b> sets out with no idea. The first people on the road are the grown-ups. <b>The Magician</b> can do things, and <b>the High Priestess</b> knows things. <b>The Empress</b> feeds everybody, <b>the Emperor</b> makes the rules, and <b>the Hierophant</b> explains why they are the rules.</p>
<p>Then the Fool grows up a bit: falls in love, or at any rate chooses, with <b>the Lovers</b>, and drives off very fast in <b>the Chariot</b>.</p>
<p>The middle of the road is quieter. The Fool learns to be gentle (<b>Strength</b>) and to be alone (<b>the Hermit</b>), and finds out about luck (<b>Wheel of Fortune</b>) and about what is fair (<b>Justice</b>). There is a long wait, upside down (<b>the Hanged Man</b>). Something ends (<b>Death</b>), and it turns out that you can mix what is left with something new (<b>Temperance</b>).</p>
<p>After that comes the weather. There is a party that is hard to leave (<b>the Devil</b>) and a great bang (<b>the Tower</b>). It goes quiet, and there is <b>the Star</b>. <b>The Moon</b> makes everything look odd, and <b>the Sun</b> comes up and it was only a coat on a chair. Something calls (<b>Judgement</b>), and the Fool gets up and answers, and there is <b>the World</b>.</p>
<p>And then somebody hands the Fool a stick, a bundle and a dog.</p>"""),
    ("A stick with a leaf on it", """<p>Wands are about doing: work that you care about, plans, energy, and the things you start on a Sunday evening. In an ordinary pack they are clubs. Some of them still have leaves on, because they are alive.</p>
<p><b>It goes like this.</b> There is a spark (<b>ace</b>). You look at the map (<b>two</b>), send off the ships (<b>three</b>), and have a party rather early (<b>four</b>). Then everybody has an opinion (<b>five</b>). You win all the same (<b>six</b>), and have to hang on to it (<b>seven</b>). Suddenly it all moves (<b>eight</b>). You are bruised and still standing (<b>nine</b>), and by the end you are carrying the lot (<b>ten</b>).</p>
<p>That is how most projects go. If you know where you are in it, you know roughly what is coming, which is a lie down.</p>
<h3>The four people</h3><p><b>The Page</b> has just had an idea. <b>The Knight</b> has left already. <b>The Queen</b> makes people want to join in, and <b>the King</b> is telling them where they are all going.</p>
<h3>A table full of wands</h3><p>Somebody wants to be doing it, and not to be talking about it. Look for who is going to be tired.</p>"""),
    ("Something to pour", """<p>Cups are about feelings: love, friends, family, and what you would say if you were braver. In an ordinary pack they are hearts.</p>
<p><b>It goes like this.</b> Your heart fills up (<b>ace</b>). There is somebody to share it with (<b>two</b>), and then friends (<b>three</b>). It goes a little flat (<b>four</b>). Something is spilt (<b>five</b>), and you think about the old days (<b>six</b>). You dream of all sorts (<b>seven</b>), and you leave something that was perfectly good (<b>eight</b>). You find that you have what you wanted (<b>nine</b>), and at last there is everybody, in the garden (<b>ten</b>).</p>
<p>Notice where the trouble comes. The four and the five are in the middle, and there is a great deal after them.</p>
<h3>The four people</h3><p><b>The Page</b> is talking to a fish. <b>The Knight</b> has written you a poem. <b>The Queen</b> knows how you are before you do. <b>The King</b> feels all of it and holds the boat steady.</p>
<h3>A table full of cups</h3><p>This is about how somebody feels, whatever the question was. Ask who it is about.</p>"""),
    ("Sharp on both sides", """<p>Swords are about thinking: words, worries, decisions and the truth. In an ordinary pack they are spades. This suit has the grimmest pictures, since most of our trouble goes on in our heads.</p>
<p><b>It goes like this.</b> You see it clearly (<b>ace</b>), and then you will not look (<b>two</b>). It hurts (<b>three</b>). You lie down (<b>four</b>). There is an argument that nobody really wins (<b>five</b>), and you get into a boat (<b>six</b>), or creep out at the back (<b>seven</b>). You think that you are trapped (<b>eight</b>). You think about it all night (<b>nine</b>). Then it is over, and the sun comes up (<b>ten</b>).</p>
<p>Look at how few of these swords are touching anybody. Most of them are standing in the grass or hanging on a wall.</p>
<h3>The four people</h3><p><b>The Page</b> asks questions. <b>The Knight</b> has stopped asking. <b>The Queen</b> tells you the truth, and <b>the King</b> has it in writing.</p>
<h3>A table full of swords</h3><p>It has been thought about enough. There is a conversation to be had, or else a good night’s sleep.</p>"""),
    ("Things you can touch", """<p>Pentacles are about what you can put your hand on: work, money, your home, your garden and your lunch. They are gold coins with a star on them, and in an ordinary pack they are diamonds. Some packs call them coins or discs.</p>
<p><b>It goes like this.</b> You get a start (<b>ace</b>), and you juggle (<b>two</b>). You learn to do it properly, with others (<b>three</b>). You save some, and sit on it (<b>four</b>). There is a cold spell (<b>five</b>), and somebody helps (<b>six</b>). You wait for it to grow (<b>seven</b>), and practise while you wait (<b>eight</b>). You have a garden of your own (<b>nine</b>), and then a house full of people and dogs (<b>ten</b>).</p>
<p>It is the slowest suit. Nothing much happens in an afternoon. A lot has happened by the end.</p>
<h3>The four people</h3><p><b>The Page</b> is taking notes. <b>The Knight</b> is still there. <b>The Queen</b> has made soup, and <b>the King</b> has bought the restaurant.</p>
<h3>A table full of pentacles</h3><p>It is about work, or the rent. Count it once, and then do something with your hands.</p>"""),
]
UNDER = ["The 22 big cards, in their order. Each has its own two pages, after these.", "Doing: plans, energy and getting going.", "Feeling: love, friends and family.", "Thinking: words, worries and decisions.", "Having: work, money and home."]


def short_name(n):
    return re.sub(r"^The | of (Wands|Cups|Swords|Pentacles)$", "", NAMES[n]) if n != 10 else "Wheel"


def opener(s):
    key, name, cards = SUITS[s]
    grid = "".join(f'<li><a href="#c{n}">{pic(n)}<span>{short_name(n)}</span></a></li>' for n in cards)
    title, words = STORY[s]
    return f"""<section class="grid {key} g{len(cards)}" id="{key}"><h2>{name}</h2><p>{UNDER[s]}</p><ul>{grid}</ul></section>
<section class="story {key}"><h2>{title}</h2>{words}</section>"""


def table(s):
    key, name, cards = SUITS[s]
    return f'<table class="{key}"><thead><tr><th>{name}</th><th>The right way up</th><th>Upside down</th></tr></thead><tbody>' + "".join(
        f'<tr><th><a href="#c{n}">{f"{n} " if n < 22 else ""}{short_name(n)}</a></th><td>{esc(CARDS[n]["key"][0])}</td><td>{esc(CARDS[n]["key"][1])}</td></tr>' for n in cards) + "</tbody></table>"


def plan(places, w, h, cards=None, wide=20):
    """Places on the table, from (name, x, y), in card widths and heights. With cards it shows them."""
    top = min(y for _, _, y in places)
    out = ""
    for i, (name, x, y) in enumerate(places):
        across = " across" if name == "What crosses it" else ""
        out += f'<div class="{across}" style="left:{x * wide * 1.12:.1f}mm;top:{(y - top) * wide * 1.62:.1f}mm;width:{wide}mm">' + (pic(*cards[i]) if cards else f"<i>{i + 1}</i>") + (f"<span>{name}</span>" if cards else "") + "</div>"
    return f'<div class="plan" style="width:{w}mm;height:{h}mm">{out}</div>'


# one whole reading. The places are as src/core/spreads.ts has them
FIVE = [("The heart", 1, 0.55), ("Behind it", 0, 0.55), ("A help", 2, 0.55), ("The snag", 1, 1.65), ("Suggestion", 1, -0.55)]
# the same cross as in spreads.ts, spread out a little so that the second card has room
TEN = [("The heart of it", 1.35, 1), ("What crosses it", 1.35, 1), ("Above it", 1.35, 0), ("Beneath it", 1.35, 2), ("Behind you", 0, 1), ("In front of you", 2.7, 1), ("You", 3.95, 2.5), ("People around you", 3.95, 1.5), ("Hope or fear", 3.95, 0.5), ("To take away", 3.95, -0.5)]
DEALT = [(CARD["Three of Pentacles"], False), (CARD["Six of Cups"], False), (CARD["Queen of Swords"], False), (CARD["Knight of Wands"], False), (CARD["Four of Pentacles"], True)]
VALUE = lambda n: n if n < 22 else (n - 22) % 14 + 1
TOTAL = sum(VALUE(n) for n, _ in DEALT)
ADDS = sum(map(int, str(TOTAL)))


def whole():
    told = ["You asked about a market stall, and here are people making something. So it is about doing a job together. It says nothing about jam yet.",
            "Two children in a garden. You have known each other a long time. Perhaps you want the stall, and perhaps you want those summers back.",
            "The one who says it plainly. She holds a sword and a hand out, both at once. It might be somebody you know, and it might have to be you.",
            "A splendid rider, nearly out of sight. Your friend has bought the gazebo already, has she not?",
            "The one who holds on tight, but the other way up, so the arms are open. Put some money in. Count it first, once, and make it a sum that you could lose and still laugh."]
    kinds = [0, 0, 2, 1, 3]
    return "".join(f'<li><h3>{place}</h3><p><b>{NAMES[n]}{", upside down" if d else ""}.</b> <i>{esc(SAYS(n, k, int(d)))}</i></p><p>{t}</p></li>' for (place, _, _), (n, d), k, t in zip(FIVE, DEALT, kinds, told))


def page():
    art = paintings()
    font = lambda p, f: data(open(os.path.join(ROOT, "node_modules", "@fontsource", p, "files", f), "rb").read(), "font/woff2")
    small = "".join(f".c{n}{{background-image:url({art['small', n]})}}" for n in range(78))
    chapters = [("start", "Start here"), ("pack", "What is in the pack"), ("suits", "The four suits"), ("numbers", "Work out a small card"), ("people", "The people"), ("look", "Look before you look it up"), ("down", "Upside down"), ("ask", "What to ask"), ("first", "Your first reading"), ("stuck", "When it makes no sense"),
                ("three", "Three cards"), ("five", "Five cards"), ("whole", "One reading, start to finish"), ("table", "Look at the whole table"), ("yes", "Yes or no"), ("ten", "The ten-card cross"), ("hard", "The cards that look bad"), ("others", "Reading for other people")]
    after = [("short", "All 78 in a few words"), ("old", "Where the cards come from"), ("works", "Does it work?"), ("games", "Games to learn them by"), ("own", "Pages for your own readings")]
    line = lambda i, t, n, c="": f'<li class="{c}"><a href="#{i}"><span>{t}</span><span>{n}</span></a></li>'
    contents = "".join(line(i, t, AT[i]) for i, t in chapters) + "".join(line(k, f"{n}, one by one" if s else "The 22 big cards, one by one", OPEN(s), "suit " + k) for s, (k, n, _) in enumerate(SUITS)) + "".join(line(i, t, AT[i]) for i, t in after)
    mine = lambda rows, n=2: '<div class="mine"><p>Date <u></u> What I asked <u class="long"></u></p>' + "".join(f"<p><span>{r}</span><u class='rest'></u></p>" for r in rows) + "<p>What I made of it</p>" + '<p><u class="full"></u></p>' * n + "</div>"
    fours = "".join(f'<li class="{k}">{pic(n)}<div><h3>{t}</h3><p>{w}</p></div></li>' for k, n, t, w in (("wands", 22, "Wands: doing", "Plans, energy, work you care about. What gets you out of bed. Clubs, in an ordinary pack."), ("cups", 36, "Cups: feeling", "Love, friends, family. What you would say if you were braver. Hearts."),
        ("swords", 50, "Swords: thinking", "Words, worries, decisions, the truth. What keeps you awake. Spades."), ("coins", 64, "Pentacles: having", "Money, work, your home and your lunch. What you can put your hand on. Diamonds.")))
    numbers = "".join(f"<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in (("Ace", "A start", "Cups: a new feeling"), ("Two", "A pair, or a choice", "Swords: not choosing"), ("Three", "It grows, and others join in", "Pentacles: a job done together"), ("Four", "It holds still", "Swords: a rest"), ("Five", "Trouble", "Cups: something spilt"),
        ("Six", "It gets easier", "Swords: calmer water"), ("Seven", "A test, or a think", "Wands: holding your ground"), ("Eight", "It moves, or you work at it", "Pentacles: practice"), ("Nine", "Nearly there", "Wands: tired, one more go"), ("Ten", "All of it, and maybe too much", "Wands: carrying the lot")))
    people = "".join(f'<li>{pic(n)}<div><h3>{t}</h3><p>{w}</p></div></li>' for n, t, w in ((CARD["Page of Cups"], "The Page is learning it", "Young, or new to it. Pages often bring a message too."), (CARD["Knight of Swords"], "The Knight is off doing it", "All of one thing, and usually too much of it. The Knight of Pentacles is the one who stays where he is."),
        (CARD["Queen of Wands"], "The Queen understands it", "She has it inside her, and other people feel better for being near."), (CARD["King of Pentacles"], "The King is in charge of it", "He uses it out in the world, and sometimes he uses it on you.")))
    crossing = "".join(f"<li><b>{n}.</b> {w}</li>" for n, _, _ in TEN for w in [{
        "The heart of it": "What this is about, under what you asked.", "What crosses it": "What is in the way. It lies across the first card, so there is no right way up. Read it as you would a snag.", "Above it": "The best you can see from here. Something to aim at, or to lean on.",
        "Beneath it": "What it all stands on. You may not have mentioned it.", "Behind you": "What has already happened, and is on its way out.", "In front of you": "The next bit of road, and something to try on it.",
        "You": "How you are in all this. People often frown at this one.", "People around you": "What they bring to it, help included.", "Hope or fear": "One card for both, since they are often the same thing.", "To take away": "In 1910 this was “what will come”. Here it is something to do about it."}[n]])
    hard = "".join(f"<p><b>{link(CARD[n])}</b> {w}</p>" for n, w in (("Death", "is an ending that makes room. It is not about anybody dying. If you read for somebody else, say so before you say anything clever."), ("The Devil", "is a habit, with a loose chain."), ("The Tower", "is a surprise. Some people are pleased about it by Friday."),
        ("Three of Swords", "hurts, and it is honest about it."), ("Ten of Swords", "is the end of a bad patch. Nobody ever looks at the sunrise."), ("Nine of Swords", "is a worry, and it has not happened.")))
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>ARCANON: a beginner’s book of the tarot</title><style>
@font-face {{ font-family: Marcellus; src: url({font("marcellus", "marcellus-latin-400-normal.woff2")}); }}
@font-face {{ font-family: Sans; src: url({font("alegreya-sans", "alegreya-sans-latin-400-normal.woff2")}); }}
@font-face {{ font-family: Sans; font-style: italic; src: url({font("alegreya-sans", "alegreya-sans-latin-400-italic.woff2")}); }}
@font-face {{ font-family: Sans; font-weight: 700; src: url({font("alegreya-sans", "alegreya-sans-latin-700-normal.woff2")}); }}
@page {{ size: 148mm 210mm; margin: 13mm 13mm 14mm; @bottom-center {{ content: counter(page); font: 10pt Sans, sans-serif; color: #5b2a66; }} }}
@page bare {{ margin: 0; @bottom-center {{ content: none; }} }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
:root, .major {{ --k: #5b2a66; --t: #e6d9e8; }} .wands {{ --k: #a8391f; --t: #f8dcc8; }} .cups {{ --k: #2a5784; --t: #d2e1ee; }} .swords {{ --k: #4a6156; --t: #dce4dd; }} .coins {{ --k: #7d5a0c; --t: #f4e4b9; }}
body {{ margin: 0; font: 11.6pt/1.4 Sans, sans-serif; color: #25103d; }}
section {{ break-after: page; }} section:last-child {{ break-after: auto; }}
h1, h2, h3 {{ font-family: Marcellus, serif; font-weight: 400; }} h2 {{ font-size: 22pt; line-height: 1.08; margin: 0 0 4mm; color: var(--k); }} h3 {{ font-size: 13.5pt; line-height: 1.15; margin: 4.5mm 0 1mm; color: #a8391f; }}
p {{ margin: 0 0 2.4mm; }} a {{ color: inherit; text-underline-offset: 0.16em; }} img {{ display: block; }} ol, ul {{ margin: 0 0 3mm; padding-left: 5mm; }} li {{ margin-bottom: 1.6mm; }}
.c {{ display: block; aspect-ratio: 520 / 787; background-size: cover; border-radius: 0.8mm; }} .down {{ transform: rotate(180deg); }} {small}
.row {{ display: grid; grid-auto-flow: column; grid-auto-columns: 25mm; gap: 3mm; justify-content: center; margin: 3mm 0 4mm; }}
.cover, .plate, .last {{ page: bare; height: 210mm; position: relative; overflow: hidden; }}
.plate {{ background: var(--t); display: grid; place-items: center; }} .plate img {{ width: 124mm; }}
.cover {{ background: #25103d; color: #f7e9cf; text-align: center; }} .cover h1 {{ font-size: 46pt; line-height: 1; letter-spacing: 0.08em; margin: 17mm -0.08em 4mm 0; }} .cover p {{ font: 17pt/1.25 Marcellus, serif; margin: 0; }}
.cover img {{ position: absolute; width: 72mm; border: 1.6mm solid #fbf2e2; box-shadow: 0 1.5mm 6mm rgb(0 0 0 / 0.5); }} .last {{ background: #25103d; display: grid; place-items: center; }} .last img {{ width: 84mm; border: 1.6mm solid #fbf2e2; }}
.contents {{ list-style: none; padding: 0; margin-bottom: 2.6mm; }} .contents li {{ margin: 0; }} .contents a {{ display: flex; justify-content: space-between; text-decoration: none; font-size: 11pt; line-height: 1.18; padding: 0.24mm 0; border-bottom: 0.2mm solid #e6d9e8; }} .contents .suit a {{ background: var(--t); color: var(--k); padding: 0.5mm 1.6mm; border: 0; }}
.with {{ list-style: none; padding: 0; margin: 4mm 0; }} .with li {{ display: grid; grid-template-columns: 21mm 1fr; gap: 5mm; align-items: center; margin-bottom: 3.6mm; }} .with h3 {{ margin: 0 0 0.6mm; color: var(--k); }} .with p {{ margin: 0; }}
.card {{ font-size: 12pt; line-height: 1.34; }} .card h2 {{ margin-bottom: 0.8mm; font-size: 24pt; }} .card h2 small {{ font-size: 15pt; margin-right: 1mm; color: #a8391f; }} .means {{ font: 14pt/1.2 Marcellus, serif; margin-bottom: 3mm; }} .card h3 {{ font-size: 12.5pt; margin: 2.8mm 0 0.5mm; }} .card p {{ margin-bottom: 1.6mm; }}
.look {{ display: grid; grid-template-columns: 1fr 28mm 28mm; gap: 3mm; align-items: center; margin-bottom: 1mm; }} .look h3 {{ margin-top: 0; }} .look p {{ margin: 0; }} .look figure {{ margin: 0; font-size: 9pt; line-height: 1.2; text-align: center; color: #6b5a70; }} .look img {{ width: 28mm; margin-bottom: 0.6mm; }}
.asked {{ background: var(--t); margin: 3.2mm 0; padding: 2.4mm 3mm; border-radius: 1mm; }} .asked p {{ margin: 0; }} .asked i {{ white-space: nowrap; }} .apart span {{ color: #a8391f; }}
.grid ul {{ list-style: none; padding: 0; display: grid; margin: 4mm 0 0; }} .grid li {{ margin: 0; }} .grid a {{ text-decoration: none; }} .grid span {{ display: block; text-align: center; font-size: 9.6pt; line-height: 1.15; padding-top: 0.8mm; white-space: nowrap; }} .g22 ul {{ grid-template-columns: repeat(6, 18.6mm); justify-content: space-between; row-gap: 4mm; }} .g22 span {{ font-size: 8.8pt; }} .g14 ul {{ grid-template-columns: repeat(5, 22.4mm); justify-content: space-between; row-gap: 5mm; }}
.story b {{ color: var(--k); }}
table {{ width: 100%; border-collapse: collapse; margin-bottom: 3mm; }} th, td {{ text-align: left; vertical-align: top; padding: 1.12mm 2mm 1.12mm 0; border-bottom: 0.2mm solid #d9c9dc; }} thead th {{ color: #a8391f; font-weight: 400; }} tbody th a {{ text-decoration: none; }}
.short table {{ font-size: 9.7pt; line-height: 1.16; margin: 0; }} .short th, .short td {{ padding: 0.8mm 2mm 0.8mm 0; }} .short thead th {{ font: 12pt/1.2 Marcellus, serif; color: var(--k); }} .short tbody th {{ color: var(--k); white-space: nowrap; }} .short table + table {{ margin-top: 4mm; }} .short h2 {{ margin-bottom: 2mm; }}
.plan {{ position: relative; margin: 3mm auto 4mm; }} .plan > div {{ position: absolute; }} .plan i {{ display: grid; place-items: center; aspect-ratio: 520 / 787; background: #e6d9e8; border: 0.25mm solid #5b2a66; border-radius: 0.8mm; font: 14pt Marcellus, serif; }} .plan span {{ display: block; text-align: center; font-size: 9.6pt; line-height: 1.2; padding-top: 0.6mm; }} .plan .across {{ transform: rotate(90deg); }} .plan .across i {{ background: #f8dcc8; align-items: start; padding-top: 0.6mm; }} .plan .across i {{ font-size: 11pt; }}
.told {{ list-style: none; padding: 0; margin: 0 0 3mm; }} .told li {{ border-left: 1.4mm solid #c9a5d2; padding-left: 3.5mm; margin-bottom: 2.6mm; }} .told h3 {{ margin: 0; font-size: 11.6pt; }} .told p {{ margin: 0; line-height: 1.32; }} .told i {{ color: #5b2a66; }}
#tenth ol {{ padding: 0; list-style: none; counter-reset: n; }} #tenth li {{ counter-increment: n; display: block; padding-left: 7mm; position: relative; margin-bottom: 2mm; }} #tenth li::before {{ content: counter(n); position: absolute; left: 0; font-family: Marcellus; color: #a8391f; }}
.mine {{ border-top: 0.4mm solid #5b2a66; padding-top: 4.5mm; margin-bottom: 4mm; }} .mine p {{ margin-bottom: 3.6mm; display: flex; gap: 2mm; align-items: end; }} .mine u {{ height: 1em; width: 22mm; border-bottom: 0.25mm solid #25103d; text-decoration: none; }} .mine u.long, .mine u.rest, .mine u.full {{ flex: 1; }}
</style><body>
<section class="cover"><h1>ARCANON</h1><p>A beginner’s book<br>of the tarot</p>
<img src="{art['kitchen', 9]}" alt="The Hermit" style="left:-7mm;top:90mm;transform:rotate(-12deg)"><img src="{art['kitchen', 17]}" alt="The Star" style="right:-7mm;top:90mm;transform:rotate(12deg)"><img src="{art['kitchen', 0]}" alt="The Fool" style="left:38mm;top:78mm"></section>
<section><h2>What is in here</h2><ol class="contents">{contents}</ol>
<p>On a screen, choose two pages side by side, with a cover page, and each painting faces its words.</p></section>
<section id="start"><h2>Start here</h2>
<p>There are 78 cards in this pack, and you do not have to learn them. Most people who read cards began with one a day and a book in the other hand. This is the book.</p>
<p>Each card is a picture of somebody doing something. A person walks towards a cliff. A person has too many sticks. You look at it and think, oh, that is me on Mondays. That is most of what goes on. The rest is knowing what people usually say about the picture, and that is what the big half of this book is for.</p>
<h3>You do not have to believe in it</h3><p>The cards fall by chance. There is no scientific evidence that they know anything, and nothing in here predicts anything. What a card can do is give you a question that you had not thought of, about something you had been walking round. You do the rest.</p>
<h3>What you need</h3><p>A tarot pack, from any maker. The pictures here are ARCANON’s own, and they show the old scenes, so they will look like most packs that you can buy. If you have none, the cards shuffle themselves at <a href="https://arcanon.retroverse.studio/">arcanon.retroverse.studio</a>, and there are three packs there to print and cut out.</p>
<h3>Which pack is in this book?</h3><p>All three. The large painting is from <b>Kitchen Table</b>. The two small ones beside the words are the same card in <b>Sideshow</b>, on the left, and in <b>Small Hours</b>. They mean the same.</p>
<p>In a hurry? Go to {see("first", "your first reading")}.</p></section>
<section id="pack"><h2>What is in the pack</h2>
<p>It is an ordinary pack of cards with a few people added, and then 22 extra cards on top.</p>
<h3>The 22 big ones</h3>{row(0, 9, 13, 19)}
<p>These are the famous ones. Each has a name, and a number from 0 to 21. They are about the large things: beginnings, choices, luck, endings, hope. Books call them the major arcana, which is Latin for the bigger secrets. Nobody has kept them very secret.</p>
<h3>The 56 small ones</h3>{row(CARD["Four of Cups"], CARD["Eight of Pentacles"], CARD["Seven of Swords"], CARD["Ten of Wands"])}
<p>These are about ordinary days: work, friends, rows, money, being tired. They come in four suits, and each suit goes from an ace to a ten, and then a page, a knight, a queen and a king. Books call them the minor arcana.</p>
<p>Begin with only the 22 if you like. Many people do. The others will wait.</p></section>
<section id="suits"><h2>The four suits</h2><p>Each suit looks after a part of life. If you know which, you know half of what a small card means.</p><ul class="with tight">{fours}</ul>
<p>Say that you asked about a job, and a cup turns up. The card is not telling you about the pay. It wants to know how you feel when you go in there.</p>
<p>Each suit has a colour in this book: orange for wands, blue for cups, grey-green for swords and gold for pentacles. The 22 are purple.</p></section>
<section id="numbers"><h2>Work out a small card</h2><p>The number is the other half. Each suit tells a story from one to ten, and the same sort of thing happens at the same place.</p>
<table><thead><tr><th>Number</th><th>Roughly</th><th>So, for one</th></tr></thead><tbody>{numbers}</tbody></table>
<h3>Put them together</h3><p>Take the Five of Cups. A five is trouble, and cups are feelings. So something has gone wrong, and somebody is sad about it. Now look at the picture on page {PAGE(CARD["Five of Cups"]) - 1}. You had it.</p>
<p>It does not come out as neatly for every card, because people made these up over a long time and did not hold a meeting. It will get you through a reading without the book.</p></section>
<section id="people"><h2>The people</h2><p>Sixteen of the small cards are people. Take the suit, and ask what somebody would be like who was made of nothing else.</p><ul class="with tight">{people}</ul>
<h3>Who is it?</h3><p>Somebody you know, or you, today. Or it is the way to go about it: do this as she would. See which of them makes you sit up.</p>
<p>A queen can be a man and a king can be a woman. A page can be 80, on the first day of a pottery class.</p></section>
<section id="look"><h2>Look before you look it up</h2><p>Before you turn to the words, give the picture one minute. Ask it these.</p>
<div class="row big">{pic(CARD["Eight of Cups"])}</div>
<ul><li><b>What is going on?</b> Say it as you would to somebody on the telephone.</li><li><b>Where are they looking?</b> This is often the whole card.</li><li><b>What is the weather doing?</b></li><li><b>What did they leave behind?</b></li><li><b>Where would you be in it?</b> You need not be the main person. You could be the dog.</li></ul>
<p>Here is somebody walking away up a hill at night. They have left eight good cups behind, neatly stacked. Nobody pushed them.</p>
<p>You have just read the Eight of Cups. The book will tell you what other people have said about it, on page {PAGE(CARD["Eight of Cups"])}, and it can only add to that. If the book says one thing and the picture says another to you, go with the picture. You are the one who is asking.</p></section>
<section id="down"><h2>Upside down</h2><p>When you shuffle, some of the cards get turned round, and then they come up on their heads. You have a choice about this.</p>
{row(17, (17, True))}
<h3>You can ignore it</h3><p>Turn it the right way up and carry on. Plenty of good readers do that. For your first month it is the best idea.</p>
<h3>Or you can read it</h3><p>Upside down does not mean the opposite, and it does not mean something bad. It is the same card, having a bad day. Usually it is one of these:</p>
<ul><li><b>There is less of it.</b> The Star is hope. Upside down, there is a cloud in front of it.</li><li><b>There is too much of it.</b> Temperance is mixing. Upside down, somebody has overdone it.</li><li><b>It is nearly over.</b> The Nine of Swords is a bad night. Upside down, it is getting light.</li></ul>
<p>As you can see from the last one, a hard card is often kinder upside down. The Devil’s chain comes off. The snow stops.</p>
<p>When you turn a card over, turn it sideways, like the page of a book. If you flip it end over end, you change which way up it was.</p></section>
<section id="ask"><h2>What to ask</h2><p>You can ask nothing, and see what comes. But a question gives the card something to be about, and some questions are easier for it than others.</p>
<table><thead><tr><th>Harder to use</th><th>Easier to use</th></tr></thead><tbody><tr><td>Will they ring me?</td><td>What do I want from them?</td></tr><tr><td>Is he the one?</td><td>What am I like when I am with him?</td></tr><tr><td>Will the exam go well?</td><td>What would help me on the day?</td></tr><tr><td>Should I leave?</td><td>What keeps me here?</td></tr></tbody></table>
<p>The ones on the left want a yes, a no, or a date. A picture of somebody juggling is no good at dates. The ones on the right begin with <b>what</b> or <b>how</b>, and a picture can answer those.</p>
<h3>Ask about your own side</h3><p>“What is she thinking?” is a question for her. “Why does it bother me so much?” is one for you, and you have the only copy of the answer.</p>
<h3>Some things are not for cards</h3><p>If it is about your health, the law or more money than you can spare, ask somebody who does it for a living. The Queen of Pentacles means well and has no training.</p>
<h3>Write it down</h3><p>Do it before you shuffle. Otherwise the question has a way of changing, to suit the card.</p></section>
<section id="first"><h2>Your first reading</h2><p>One card, and about three minutes.</p>
<ol><li>Think of something ordinary that is on your mind. Leave the big one for later in the month.</li><li>Shuffle for as long as you like. Any way will do, and so will spreading them on the table and stirring.</li><li>Take a card. From the top, from the middle, or the one that is sticking out.</li><li>Look at it for a minute, before you look it up.</li><li>Find it. The big ones begin on page {PAGE(0) - 1}, and then come {", ".join(f"{n.lower()} on page {PAGE(c[0]) - 1}" for _, n, c in SUITS[1:4])} and pentacles on page {PAGE(64) - 1}.</li><li>Say one sentence about your question that has the card in it.</li></ol>
<div class="with"><li>{pic(CARD["Two of Pentacles"])}<div><h3>Two of Pentacles</h3><p>You asked about this week. Somebody is dancing on one leg and keeping two things up. “I can do both of them, if nobody hands me a third.”</p></div></li></div>
<p>That was a reading. If it made you think of something, it worked. If it did not, put the card back, with no hard feelings.</p>
<h3>One a day</h3><p>Do this every morning for a month, and look back in the evening to see what the card might have been. By the end you will know a good part of the pack, and what sort of month it was.</p></section>
<section id="stuck"><h2>When it makes no sense</h2><p>It happens to everybody, and a great deal at first. Try these, in this order.</p>
<h3>Say what you see</h3><p>Out loud, like a child with a picture book. “There is a man, and he is asleep, and he has kept his armour on.” It is hard to say that and not think of somebody.</p>
<h3>Make it smaller</h3><p>The Tower may be the shelf in the bathroom. Death may be the end of the good jam. Big cards can be about small things, and they often are, on a Tuesday.</p>
<h3>Turn the question over</h3><p>You asked about the job, and you got a card about family. What if the question about the job is really that one?</p>
<h3>Ask what it is not</h3><p>If you had drawn the Sun, you would have known what to think. You did not. What is the difference between that card and this one?</p>
<h3>Leave it out</h3><p>Stand it against the kettle, and look at it when you go past. Some of them take until Thursday.</p>
<h3>What not to do</h3><p>Do not go on shuffling until you get one that you like. You know which one you are hoping for. That is your answer, and you got it without the cards.</p></section>
<section id="three"><h2>Three cards</h2><p>When one card a day feels easy, lay three, from left to right. Decide what each place is for <b>before</b> you turn anything over. The place matters as much as the card does.</p>
{row(CARD["Ten of Wands"], CARD["Ten of Wands"], CARD["Ten of Wands"])}
<p>Say that the Ten of Wands turns up, the one with all the sticks. In the first place it says what is going on: <b>you are doing too much</b>. In the second it is the snag: <b>you said yes ten times</b>. In the third it is a suggestion: <b>put some down</b>. It is the same card, and it says three different things.</p>
<h3>Two good sets of places</h3><table><tbody><tr><th>For a problem</th><td>How it is</td><td>The snag</td><td>A suggestion</td></tr><tr><th>For a story</th><td>The past</td><td>The present</td><td>The future</td></tr></tbody></table>
<p>The future in this book is always something for you to try. It is no use being told what is going to happen, and in any case the cards do not know.</p>
<p>You can make up places of your own. For two people: me, you, and the thing between us. For a choice: this one, that one, and what I am forgetting.</p></section>
<section id="time"><h2>Three, as a story</h2><p>Somebody asks: <b>how do I get on with the new people next door?</b></p>
<div class="row big3">{pic(CARD["Five of Wands"])}{pic(CARD["Two of Swords"])}{pic(CARD["Page of Cups"])}</div>
<ul class="told"><li><h3>The past: Five of Wands</h3><p>Everybody waving a stick. There was a row, then, with a good deal of noise and nobody hurt. It was about the hedge.</p></li><li><h3>The present: Two of Swords</h3><p>Now nobody is looking. Both sides have their arms crossed, and it is making their arms ache.</p></li><li><h3>The future: Page of Cups</h3><p>Something to try. Someone young at heart is talking to a fish. So it wants something friendly and a bit silly, and not a letter from the council.</p></li></ul>
<h3>Now join them up</h3><p>“We had a row about the hedge, <b>so</b> now we do not speak, <b>but</b> I could take round some of the plums.”</p>
<p>It is the joining words that do it. Three meanings in a line are only three meanings. When you put in <b>so</b> and <b>but</b> and <b>because</b>, you find out what you think.</p>
<p>Look along the row as well. Sticks, then swords, then a cup. It gets quieter.</p></section>
<section id="five"><h2>Five cards</h2><p>This is for a question with a bit of a story behind it. The cards lie in a cross, and you turn them over in this order.</p>{plan(FIVE, 66, 108, wide=19.5)}
<ol><li><b>The heart.</b> What it is really about.</li><li><b>Behind it.</b> How it came to be like this.</li><li><b>A help.</b> Something, or somebody, that is on your side.</li><li><b>The snag.</b> A good card here can still be a snag. Too much sun, for example.</li><li><b>A suggestion.</b> Something to try.</li></ol></section>
<section id="whole"><h2>One reading, start to finish</h2><p>Somebody asks: <b>my friend wants us to start a market stall and sell jam. What am I not seeing?</b> They shuffle and lay five.</p>{plan(FIVE, 80, 130, DEALT, wide=24)}
<p>The top one is upside down. Before you read the page beside this one, cover it up and have a go.</p></section>
<section><h2>And here is one way to tell it</h2><ul class="told">{whole()}</ul>
<p><b>Joined up:</b> we have been friends for ever, <b>so</b> of course I want to. It could be good work. <b>But</b> she is already at the gate, <b>so</b> I had better say plainly how much I can put in.</p>
<h3>Somebody else’s five</h3><p>Suppose that a person whose band is getting back together had dealt the same cards. The work, the old days, somebody honest, somebody in a hurry, some money. The cards did not know if it was jam or drums. The person did.</p></section>
<section id="table"><h2>Look at the whole table</h2><p>When you have read each card, sit back and look at all of them. Do this one last, as it is where the good things are.</p>
<h3>Count</h3><ul><li><b>Which suit is there most of?</b> A lot of cups is about feelings, whatever the question was. If there is one suit missing altogether, wonder about that.</li><li><b>How many big ones?</b> In a full pack fewer than one in three is big. If most of yours are, it matters to you. If there are none, it is about the washing up, and you can stop worrying.</li><li><b>Are there people?</b> Who are they looking at?</li><li><b>Is a number there twice?</b> Two fives are twice the trouble. Two aces are two ways to begin.</li></ul>
<h3>Add them up</h3><p>Readers have an old trick for this. Add the numbers on the cards. An ace is 1, a page is 11, a knight 12, a queen 13 and a king 14. If it comes to more than 22, add the two digits together. The answer is one of the big cards, and 22 is the Fool.</p>
<div class="with"><li>{pic(ADDS)}<div><p>The stall and the jam: {" + ".join(str(VALUE(n)) for n, _ in DEALT)} = {TOTAL}, and {" + ".join(str(TOTAL))} = {ADDS}. That is {link(ADDS)}. So it adds up to what is fair, and somebody ought to write down who gets what.</p></div></li></div>
<p>It is only a sum. But it gives you one card to end on, and that is a kind thing to give to somebody.</p></section>
<section id="yes"><h2>Yes or no</h2><p>Sometimes you do want a yes or a no. Shuffle well, so that some of the cards get turned round, and lay three.</p>
<p>The right way up says yes, and upside down says no. Most of them win. Three the same is a plain answer, and two out of three only leans that way.</p>
{row(CARD["Four of Wands"], (CARD["Seven of Cups"], True), 7)}
<p>Two say yes and one says no. It leans to yes. Then look at who said what. The no is a cloud full of cups, upside down: too many ideas, and now fewer. So it may be yes, once you have chosen which.</p>
<h3>How good is it?</h3><p>It is exactly as wise as tossing three coins. If half of the pack is turned round, each answer comes up as often as the other.</p>
<p>It is good for one thing. While the last card is turning over, you will find that you are hoping. Notice what for. You can put the cards away then, as they have done their job.</p>
<h3>Please do not</h3><p>Do not choose a house, a doctor or a husband with it. It is about right for whether to have the pudding.</p></section>
<section id="ten"><h2>The ten-card cross</h2><p>This one is famous. It is called the Celtic Cross, and it was printed in a book by A. E. Waite in 1910. It takes ten cards, and most of an evening.</p>{plan(TEN, 104, 123, wide=19)}
<p>The second card lies across the first. Then come four around them, and four up the side, from the bottom.</p>
<p>Leave it until you know a few cards by sight. Ten strangers at once is a party where you know nobody.</p></section>
<section id="tenth"><h2>What the ten are for</h2><ol>{crossing}</ol>
<h3>How to get through ten</h3><p>Do not read them in a list. Read the first two as one thing, a matter and what is in its way. Then the four around it. Then go up the side, which is about you. Two cards on opposite sides are worth comparing: what is behind you with what is in front, and what is above with what is beneath.</p>
<p>If it gets too much, stop at six. Nobody will know.</p></section>
<section id="hard"><h2>The cards that look bad</h2><p>Some of these pictures would give anybody a turn. It helps to know them before you meet one at midnight.</p>
{row(13, 15, 16, CARD["Ten of Swords"])}{hard}
<p>There is no card in the pack that means you are in for it. If a card frightens you, look at what else is in the picture. There is nearly always a flower, a window, a bridge or a sunrise. Somebody put it there on purpose.</p>
<h3>And some that look good</h3><p>The Sun can be so bright that you miss something. The Nine of Cups is pleased with itself. A lovely card in the place for the snag is still the snag.</p></section>
<section id="others"><h2>Reading for other people</h2><p>Sooner or later, somebody will see the cards and say “do me”. This is how to do it and stay friends.</p>
<h3>Let them go first</h3><p>Turn the card over and ask what they see. Then be quiet for longer than is comfortable. What they say will be better than what is in this book, and it will be about them.</p>
<h3>Say it with a question mark</h3><p>“Is somebody carrying too much?” is something they can answer. “You are carrying too much” is something they have to put up with.</p>
<h3>Do not</h3><ul><li>tell anybody what is going to happen to them. You do not know.</li><li>tell them what to do. They will do it, and then it will be your fault.</li><li>tell them about somebody who is not in the room.</li><li>say anything at all about whether anyone is ill, or expecting, or being cheated on.</li></ul>
<h3>If they are really worried</h3><p>Put the cards away. Ask how they are, and listen. If it is serious, help them to find a person whose job it is.</p>
<h3>And when it goes well</h3><p>They will say, “how did you know that?” You did not. They told you, and you were listening. It is nice to say so.</p></section>
{"".join(opener(s) + "".join(card(n, art) for n in SUITS[s][2]) for s in range(5))}
<section id="short" class="short"><h2>All 78 in a few words</h2>{table(0)}</section>
<section class="short">{table(1)}{table(2)}</section><section class="short">{table(3)}{table(4)}</section>
<section id="old"><h2>Where the cards come from</h2>
<h3>It was a game</h3><p>Tarot cards turned up in the north of Italy in about 1440. Somebody added a set of picture cards to an ordinary pack, and they beat all the others. They were called <i>trionfi</i>, triumphs, which is where we get the word <i>trump</i>. People still play. In France it is the second most popular card game.</p>
<h3>Then it was a secret</h3><p>In 1781 Antoine Court de Gébelin, in Paris, wrote that the cards were a book of wisdom from ancient Egypt. Nobody could read Egyptian writing yet, so nobody could check. There was no evidence for it, and none has turned up since.</p>
<h3>Then it was a business</h3><p>Jean-Baptiste Alliette turned his surname round and called himself Etteilla. He published the first book about telling fortunes with tarot cards, between 1783 and 1785, and brought out a pack made for it in 1789.</p>
<p>So the fortune telling is more than 300 years younger than the cards. For most of their life they were for playing with, and for cheating your uncle.</p>
<h3>The names</h3><p>Major and minor arcana are names from the 1800s, from writers on magic. People who play the card game do not use them.</p></section>
<section><h2>The woman who drew them</h2>
<p>In most old packs the Six of Swords is six swords, and nothing else. In 1909 Pamela Colman Smith drew a whole pack for A. E. Waite, in about six months. She gave nearly every small card some people and a story: the boat, the fence, the bed at three in the morning.</p>
{row(CARD["Six of Swords"], CARD["Eight of Swords"], CARD["Nine of Swords"])}
<p>She may have had the idea from photographs of a pack made in Italy in the late 1400s, the Sola Busca, which had scenes on its small cards too.</p>
<p>Her pack became the best-known tarot in the English-speaking world, and most new packs still follow her pictures. So do these. The scenes are the old ones, and the paintings are new.</p>
<h3>Two cards changed places</h3><p>In older packs Justice is number 8 and Strength is number 11. Waite swapped them, to fit the signs of the zodiac. This book has them his way. If your pack has them the other way round, nothing else changes.</p>
<h3>Other books</h3><p>They will not all agree with this one, or with each other. The outlines are shared: nobody thinks that the Ten of Cups is bad news. The details belong to whoever is telling it. When two books disagree, take the one that gives you more to think about.</p></section>
<section id="works"><h2>Does it work?</h2><p>It has been tested. Susan Blackmore, a psychologist who had read tarot cards for eight years, published three experiments in 1983.</p>
<p>People shuffled a pack, and she wrote a reading for each of them from the order of the cards, without knowing whose it was. Then each person looked for their own among ten.</p>
<p>The first group did a little better than chance, but they knew each other, and that can spoil the sums. With a second group, of strangers, it went away. Over all three experiments they could not pick out their own, and they tended to choose the most general ones.</p>
<p>When she read for people face to face, they rated the readings highly.</p>
<h3>So why does it feel true?</h3><p>A card is a picture with an open sentence under it, and you bring the question. People are very good at finding the part that fits.</p>
<p>You can try it. Ask something, turn over three cards, and make them fit. Then shuffle, and do it again with three others. They will fit as well.</p>
<h3>So why do it?</h3><p>Because you had to say what the question was. Because you looked at it from an odd side for ten minutes, with the telephone off. The thinking was yours, and so is whatever you decide.</p></section>
<section id="games"><h2>Games to learn them by</h2>
<h3>What happened next</h3><p>For two or more. Deal five cards each. Somebody puts one down and begins a story with it. The next person goes on, with one of theirs. You must say what is in the picture. The first one to get rid of all five has to end it properly.</p>
<h3>That is so you</h3><p>For friends who can take it. Turn over a card, and everybody points at the person in the room it is most like. The one with the most fingers keeps it. At the end, look at your cards. No arguing.</p>
<h3>The dull game</h3><p>For one. Take a card at breakfast and think of the most boring thing that it could mean. {link(CARD["Eight of Wands"])}: the bus will come. Then look out for it all day.</p>
<h3>Find the odd one</h3><p>For one, with the four of any number. Lay the four fives side by side, and see what is the same in all of them. Then see what is not. Do a different number each evening, and in two weeks you have met all the small cards.</p>
{row(*(22 + 14 * s + 4 for s in range(4)))}
<h3>And the real one</h3><p>The old game with trumps and tricks is still played in clubs all over France and Austria. You will need a pack that is made for it, and an uncle.</p></section>
<section id="own"><h2>One card a day</h2><p>Two weeks of them. There is no need to be neat.</p><table class="days"><thead><tr><th>Date</th><th>The card</th><th>What it might have been, by the evening</th></tr></thead><tbody>{"<tr><td></td><td></td><td></td></tr>" * 14}</tbody></table></section>
<section><h2>Three and five</h2>{mine(["The first:", "The second:", "The third:"])}{mine(["The heart:", "Behind it:", "A help:", "The snag:", "A suggestion:"], 3)}</section>
<section><h2>About this book</h2>
<p>ARCANON is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models wrote the words and the program that lays out these pages, and painted the cards. Nothing here was painted by hand, cut in lino or drawn in ink. Michael asked for the three packs and for a beginner’s book, and chose the looks. The full account is at <a href="https://github.com/retroverse-studios/arcanon/blob/main/AI-USE.md">github.com/retroverse-studios/arcanon</a>.</p>
<p>Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/arcanon/issues">open an issue or send a pull request</a>.</p>
<p>The cards shuffle themselves at <a href="https://arcanon.retroverse.studio/">arcanon.retroverse.studio</a>, where three readers will tell you what they make of them. If you have dealt your own, you can lay those out there too. No account is needed, and your question is not sent anywhere. There is a small ARCANON for the Atari 2600 at <a href="https://arcanon-2600.retroverse.studio/">arcanon-2600.retroverse.studio</a>, and both belong to <a href="https://fortune.retroverse.studio/">the Fortune Machines</a>.</p>
<p>Where the history comes from is listed at the end of <a href="https://arcanon-2600.retroverse.studio/manual.html">the Atari version’s manual</a>. The experiments are in Susan Blackmore, <i>Divination with Tarot Cards: An Empirical Study</i>, Journal of the Society for Psychical Research 52, 1983.</p>
<p>Tarot belongs to the many people who have drawn it, played it and written about it, above all Pamela Colman Smith.</p>
<p>This book is under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. You may print it, share it and change it, if you say where it came from, share it the same way and do not sell it. The pages are A5, so two fit on a sheet of A4.</p>
<p>It is all for fun.</p></section>
<section class="last"><img src="{art['kitchen', 'back']}" alt="The back of the Kitchen Table cards"></section>
</body></html>""".replace("</style>", """.big { grid-auto-columns: 38mm; } .big3 { grid-auto-columns: 34mm; } .days td { height: 10.6mm; } .days th:first-child { width: 20mm; } .days th:nth-child(2) { width: 34mm; } .days td { border-color: #b79bbd; }
.with > li { list-style: none; } .tight li { grid-template-columns: 18mm 1fr; margin-bottom: 2.4mm; }\n</style>""", 1)


def plain(t):
    return re.sub(r"\s+", "", html.unescape(re.sub("<[^>]+>", "", t)))


def pdf(text, out):
    with tempfile.TemporaryDirectory() as tmp:
        src, new = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.pdf")
        open(src, "w", encoding="utf8").write(text)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p", "--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={new}", "file://" + src], check=True, capture_output=True, timeout=170)
        if "--keep" in sys.argv:
            open("/tmp/arcanon-book.pdf", "wb").write(open(new, "rb").read())
        raw = subprocess.run(["pdftotext", new, "-"], capture_output=True, text=True, check=True).stdout.split("\f")[:-1]
        said = [plain(p) for p in raw]
        heads = [plain(m) for m in re.findall(r"<section[^>]*>(?:<h2>(.*?)</h2>)?", text)]
        if len(said) != PAGES:                      # say which sections run on to another page
            at, long = 0, []
            for h, after in zip(heads, heads[1:]):
                at += 1
                while after and at < len(said) and not said[at].startswith(after):
                    long.append(f"{h}: {' '.join(raw[at].split()[:12])}")
                    at += 1
            sys.exit(f"{len(said)} pages, not {PAGES}. These do not fit:\n" + "\n".join(long))
        for i, n in [*AT.items(), *((k, OPEN(s)) for s, (k, _, _) in enumerate(SUITS))]:
            head = plain(re.search(rf'<section[^>]*id="{i}"[^>]*><h2>(.*?)</h2>', text).group(1))
            if not said[n - 1].startswith(head):
                sys.exit(f"{i} is not on page {n}")
        for i, c in enumerate(CARDS):
            on = said[PAGE(i) - 1]
            for t in [c[k] for k in ("name", "means", "look", "up", "down", "q", "a", "apart", "tries")]:
                if any(plain(esc(s)) not in on for s in re.split(r"(?<=[.!?]) ", t)):
                    sys.exit(f"Not on the page of {c['name']}: {t}")
        # Chrome shrinks the whole book if anything sticks out at the side, and then the colour no longer reaches the edge
        subprocess.run(["pdftoppm", "-r", "100", "-f", str(PAGE(6) - 1), "-l", str(PAGE(6) - 1), "-png", "-singlefile", new, tmp + "/edge"], check=True)
        edge = Image.open(tmp + "/edge.png").convert("RGB")
        if max(edge.getpixel((edge.width - 4, edge.height // 2))[1], edge.getpixel((edge.width // 2, edge.height - 4))[1]) > 240:
            sys.exit("The colour does not reach the edge of the page: something sticks out")
        book = PdfWriter(clone_from=PdfReader(new))
        book.page_layout = "/TwoPageRight"          # opens as a book: the cover, and then two pages at a time
        book.write(out)
    print(f"{os.path.relpath(out, ROOT)}: {PAGES} pages, {os.path.getsize(out) / 1e6:.1f} MB")


def open_book(n=9):
    """The picture of the open book, for the front page."""
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "130", "-f", str(PAGE(n) - 1), "-l", str(PAGE(n)), "-png", OUT, tmp + "/p"], check=True)
        a, b = [Image.open(os.path.join(tmp, f)).convert("RGB").resize((700, 993), Image.LANCZOS) for f in sorted(os.listdir(tmp)) if f.startswith("p-")]
    m = Image.new("RGB", (1400, 993))
    m.paste(a, (0, 0)), m.paste(b, (700, 0))
    for x in range(-30, 30):                    # the fold
        s = m.crop((700 + x, 0, 701 + x, 993))
        m.paste(s.point(lambda v: int(v * (0.82 + 0.18 * abs(x) / 30))), (700 + x, 0))
    m.save(os.path.join(ROOT, "public", "art", "book.webp"), quality=84)


if __name__ == "__main__":
    pdf(page(), OUT)
    open_book()
