"""The painted prints, trimmed and framed: public/cards/linocut/.

    python3 tools/pack.py [RAW]         all of art/picked.json's pictures
    python3 tools/pack.py --sheet OUT.jpg CARD...   a look at some, large, to count things

The model leaves a paper margin, and never the same one twice. This finds the
edge of the print, cuts it out, and gives every card the same frame, so that
the pack looks like one.
"""
import json, os, sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, EDGE = 560, 827, 20                       # the shape of the cartridge's cards, so that they share a table
CREAM = (250, 240, 220)
PICKED = os.path.join(HERE, "art", "picked.json")


def printed(im):
    """The box of the print inside its margin. A row or column is margin while nearly all of it is pale and plain."""
    a = np.asarray(im.convert("RGB")).astype(int)
    h, w = a.shape[:2]
    paper = (a.min(axis=2) > 195) & (a.max(axis=2) - a.min(axis=2) < 60)

    def first(lines, most):
        n = 0
        for i, share in enumerate(lines):
            if i >= most:
                break
            if share > .82:
                n = i + 1
        return n
    m = w // 7
    x0, x1 = first(paper.mean(axis=0), m), first(paper.mean(axis=0)[::-1], m)
    y0, y1 = first(paper.mean(axis=1), m), first(paper.mean(axis=1)[::-1], m)
    return x0, y0, w - x1, h - y1


def card(path, back=False, size=1, edge=EDGE):
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = printed(im)
    grow = 5                                    # past the ragged edge of the ink
    im = im.crop((x0 + grow, y0 + grow, x1 - grow, y1 - grow))
    w, h = round((W - 2 * EDGE) * size), round((H - 2 * EDGE) * size)
    if im.width / im.height > w / h:            # trim what is over, the same from both sides
        n = round(im.height * w / h)
        im = im.crop(((im.width - n) // 2, 0, (im.width - n) // 2 + n, im.height))
    else:
        n = round(im.width * h / w)
        im = im.crop((0, (im.height - n) // 2, im.width, (im.height - n) // 2 + n))
    im = im.resize((w, h), Image.LANCZOS)
    if back:                                    # the same upside down as the right way up, so that nothing is given away
        top = im.crop((0, 0, w, h // 2))
        im.paste(top.rotate(180), (0, h - h // 2))
    if not edge:
        return im
    out = Image.new("RGB", (W, H), CREAM)
    out.paste(im, (EDGE, EDGE))
    return out


def main(raw):
    out = os.path.join(HERE, "public", "cards", "linocut")
    os.makedirs(os.path.join(out, "small"), exist_ok=True)
    picked = json.load(open(PICKED))
    for name, seed in picked.items():
        n = name if name == "back" else f"{int(name):02d}"
        im = card(os.path.join(raw, f"{n}-{seed}.png"), name == "back")
        im.save(os.path.join(out, f"card-{n}.webp"), quality=82, method=6)
        im.resize((240, 354), Image.LANCZOS).save(os.path.join(out, "small", f"card-{n}.webp"), quality=80, method=6)
    print(len(picked), "cards")


def sheet(path, names, raw, across=6, wide=330):
    ims = [card(os.path.join(raw, n + ".png"), n.startswith("back")) for n in names]
    high = wide * H // W
    o = Image.new("RGB", (across * (wide + 8), -(-len(ims) // across) * (high + 8)), "#777")
    for i, im in enumerate(ims):
        o.paste(im.resize((wide, high), Image.LANCZOS), (i % across * (wide + 8), i // across * (high + 8)))
    o.save(path, quality=88)


if __name__ == "__main__":
    RAW = os.path.join(HERE, "art", "raw")
    if sys.argv[1:2] == ["--sheet"]:
        sheet(sys.argv[2], sys.argv[3:], RAW)
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else RAW)
