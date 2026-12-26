"""The painted cards, trimmed and framed: public/cards/PACK/.

    python3 tools/pack.py [PACK ...]                     art/picked.json's pictures
    python3 tools/pack.py --sheet OUT.jpg PACK CARD...   a look at some, large, to count things

The model leaves a paper margin, and never the same one twice. This finds the
edge of the print, cuts it out, and gives every card the same frame, so that
the pack looks like one.
"""
import json, os, sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, EDGE = 560, 827, 20                       # the shape of the cartridge's cards, so that they share a table
FRAME = {"linocut": (250, 240, 220), "kitchen": (252, 243, 226), "hours": (16, 14, 20)}
GROW = {"linocut": 5, "kitchen": 20, "hours": 8}  # how far past the ragged edge of the ink to cut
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


def raw(pack):
    return os.path.join(HERE, "art", "raw", "" if pack == "linocut" else pack)


def card(path, back=False, size=1, edge=EDGE, frame=FRAME["linocut"], grow=GROW["linocut"]):
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = printed(im)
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
    out = Image.new("RGB", (W, H), frame)
    out.paste(im, (EDGE, EDGE))
    return out


def main(pack):
    out = os.path.join(HERE, "public", "cards", pack)
    os.makedirs(os.path.join(out, "small"), exist_ok=True)
    picked = json.load(open(PICKED))[pack]
    for name, seed in picked.items():
        n = name if name == "back" else f"{int(name):02d}"
        im = card(os.path.join(raw(pack), f"{n}-{seed}.png"), name == "back", frame=FRAME[pack], grow=GROW[pack])
        im.save(os.path.join(out, f"card-{n}.webp"), quality=82, method=6)
        im.resize((240, 354), Image.LANCZOS).save(os.path.join(out, "small", f"card-{n}.webp"), quality=80, method=6)
    print(pack, len(picked), "cards")


def sheet(path, pack, names, across=6, wide=330):
    ims = [card(os.path.join(raw(pack), n + ".png"), n.startswith("back"), frame=FRAME[pack], grow=GROW[pack]) for n in names]
    high = wide * H // W
    o = Image.new("RGB", (across * (wide + 8), -(-len(ims) // across) * (high + 8)), "#777")
    for i, im in enumerate(ims):
        o.paste(im.resize((wide, high), Image.LANCZOS), (i % across * (wide + 8), i // across * (high + 8)))
    o.save(path, quality=88)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--sheet"]:
        sheet(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        for name in sys.argv[1:] or [k for k, v in json.load(open(PICKED)).items() if v]:
            main(name)
