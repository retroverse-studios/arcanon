#!/usr/bin/env python3
"""The painted packs to print and cut out.

    python3 tools/sheets.py [PACK ...]

Writes public/print/sideshow-a4.pdf and sideshow-letter.pdf, and the same for
the other packs that are finished: eight fronts, then their backs,
ten times. A card is 70 by 100 mm, a little under A7, so A7 sleeves fit it; on
US Letter it is 66 by 94.3. The cartridge's own pack is the same size and is laid
out the same way (tools/deck.py in arcanon-2600). The backs are in the same
places whichever way the paper is turned over, and look the same upside down.
Two cards are left over, from 78, and say how to play.

Needs Pillow and Chrome.
"""
import base64, io, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

import pack

ROOT = pack.HERE
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SHEETS = {"a4": (297, 210, 70, 100), "letter": (279.4, 215.9, 66, 94.3)}      # across, down, and a card
CARDS = json.load(open(os.path.join(ROOT, "src/core/words.json")))["cards"]
PLAY = """<h1>How to play</h1><p>Think of a question. Shuffle. Turn over a card for each place.</p>
<h2>One card</h2><p>Today</p><h2>Three</h2><p>The past, the present, the future</p>
<h2>Five</h2><p>The heart, behind it, a help, the snag, a suggestion</p><h2>Yes or no</h2><p>Three cards. Right way up is a yes, upside down is a no.</p>"""
NAMES = {"linocut": "Sideshow", "kitchen": "Kitchen Table", "hours": "Small Hours"}
SITE = """<h1>ARCANON</h1><p>The {name} pack</p><h2>What did they say?</h2><p>Give your cards to a reader at</p><p><b>arcanon.retroverse.studio</b></p>
<p>Choose <i style="position:static;background:none">I have my own cards.</i></p><h2>For fun</h2><p>It predicts nothing.</p><p class="how">The pictures were made with generative AI models.</p>"""


def data(path, kind):
    return f"data:{kind};base64," + base64.b64encode(open(path, "rb").read()).decode()


def picture(name, item):
    n, seed = item
    im = pack.card(os.path.join(pack.raw(name), f"{n if n == 'back' else f'{int(n):02d}'}-{seed}.png"), n == "back", 1.33, 0, grow=pack.GROW[name])
    b = io.BytesIO()
    im.save(b, "JPEG", quality=76, optimize=True)
    return n, "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def sheets(name, size, art, out):
    pw, ph, cw, ch = SHEETS[size]
    k = cw / 70
    mx, my = (pw - 4 * cw) / 2, (ph - 2 * ch) / 2
    wide = 57 * k
    fronts = [f'<img src="{art[str(i)]}"><b>{c}</b>' for i, c in enumerate(CARDS)] + [f'<div class="say">{t}</div>' for t in (PLAY, SITE.replace("{name}", NAMES[name]))]

    def sheet(inside):
        h = "<section>"
        for n, c in enumerate(inside):
            h += f'<div class="card" style="left:{mx + n % 4 * cw}mm;top:{my + n // 4 * ch}mm">{c}</div>'
        for x in range(5):                                  # where to cut: in the margins only
            for y0 in (0, ph - my + .6):
                h += f'<i style="left:{mx + x * cw - .05}mm;top:{y0}mm;width:.1mm;height:{my - .6}mm"></i>'
        for y in range(3):
            for x0 in (0, pw - mx + .6):
                h += f'<i style="left:{x0}mm;top:{my + y * ch - .05}mm;height:.1mm;width:{mx - .6}mm"></i>'
        return h + "</section>"
    fonts = "".join(f"@font-face {{ font-family:{f}; src:url({data(os.path.join(ROOT, 'node_modules/@fontsource', p), 'font/woff2')}); }}"
                    for f, p in (("Marcellus", "marcellus/files/marcellus-latin-400-normal.woff2"), ("Alegreya", "alegreya-sans/files/alegreya-sans-latin-400-normal.woff2")))
    html = f"""<!doctype html><meta charset="utf-8"><title>ARCANON: the {NAMES[name]} pack</title><style>{fonts} @page {{ size:{pw}mm {ph}mm; margin:0; }} body {{ margin:0; }}
section {{ position:relative; width:{pw}mm; height:{ph}mm; overflow:hidden; break-after:page; }} section:last-child {{ break-after:auto; }}
.card {{ position:absolute; box-sizing:border-box; width:{cw}mm; height:{ch}mm; padding-top:{4.2 * k}mm; text-align:center; overflow:hidden; }}
.card img {{ display:block; margin:0 auto; width:{wide}mm; height:{wide * 787 / 520}mm; }}
.card b {{ display:block; font:{4.1 * k}mm/1 Marcellus; margin-top:{1.7 * k}mm; color:#25103d; }} .card .back {{ margin-top:{2.6 * k}mm; }}
.say {{ font:{3.9 * k}mm/1.3 Alegreya; color:#222; padding:{2 * k}mm {7 * k}mm; }} .say h1 {{ font:{7 * k}mm/1.1 Marcellus; color:#5b2a66; margin:0 0 {3 * k}mm; }}
.say h2 {{ font:{4.6 * k}mm/1.1 Marcellus; color:#b8402e; margin:{3.2 * k}mm 0 {.6 * k}mm; }} .say p {{ margin:0 0 {1 * k}mm; }} .say .how {{ margin-top:{4 * k}mm; font-size:{3 * k}mm; }}
.say b {{ font:{4.1 * k}mm/1.2 Marcellus; margin:0; }}
i {{ position:absolute; background:#777; }}</style>"""
    back = f'<img class="back" src="{art["back"]}">'
    for at in range(0, 80, 8):
        html += sheet(fronts[at:at + 8]) + sheet([back] * 8)
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "page.html")
        with open(page, "w") as f:
            f.write(html)
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d}/profile", f"--print-to-pdf={out}", "file://" + page],
                       check=True, capture_output=True, timeout=90)
    print(out, f"{os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    OUT = os.path.join(ROOT, "public", "print")
    os.makedirs(OUT, exist_ok=True)
    picked = json.load(open(pack.PICKED))
    for name in sys.argv[1:] or [k for k, v in picked.items() if len(v) == 79]:
        with ThreadPoolExecutor(6) as many:
            art = dict(many.map(lambda item: picture(name, item), picked[name].items()))
            list(many.map(lambda s: sheets(name, s, art, os.path.join(OUT, f"{NAMES[name].lower().replace(' ', '-')}-{s}.pdf")), SHEETS))
