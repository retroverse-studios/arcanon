"""Small repairs to paintings that were right but for the counting: art/raw/NN-21.png to NN-21m.png.

    python3 tools/mend.py

Nothing new is drawn. A coin too many is covered with the colour round it, and
swords and cups that are missing are copies of the ones in the same picture.
"""
import os

import numpy as np
from PIL import Image, ImageFilter

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "raw")


def load(n):
    return np.asarray(Image.open(os.path.join(RAW, f"{n}-21.png")).convert("RGB")).copy()


def save(n, a):
    Image.fromarray(a).save(os.path.join(RAW, f"{n}-21m.png"))


def cover(a, box, patch, inside=None):
    """Fill a box with a plain piece of the same picture, turned about so that it does not show."""
    x0, y0, x1, y1 = box
    p = a[patch[1]:patch[3], patch[0]:patch[2]].copy()
    p = np.concatenate([np.concatenate([p, p[:, ::-1]], 1), np.concatenate([p[::-1], p[::-1, ::-1]], 1)], 0)
    h, w = y1 - y0, x1 - x0
    t = np.tile(p, (h // p.shape[0] + 1, w // p.shape[1] + 1, 1))[:h, :w]
    m = np.ones((h, w), bool) if inside is None else inside(*np.mgrid[y0:y1, x0:x1][::-1])
    a[y0:y1, x0:x1][m] = t[m]


def disc(x, y, r):
    return lambda xx, yy: (xx - x) ** 2 + (yy - y) ** 2 < r * r


def three_of_pentacles():
    a = load(66)
    cover(a, (360, 306, 482, 428), (300, 430, 540, 476), disc(421, 367, 57))
    save(66, a)


def five_of_pentacles():
    a = load(68)
    cover(a, (504, 482, 592, 561), (612, 566, 676, 588), disc(548, 527, 43))
    cover(a, (602, 478, 692, 568), (612, 566, 676, 588), disc(647, 522, 43))
    save(68, a)


def nine_of_swords():
    a = load(58)
    swords = [Image.fromarray(a[y - 32:y + 32, 138:682]).resize((544, 50), Image.LANCZOS) for y in (125, 289, 373, 451)]
    cover(a, (130, 86, 690, 494), (150, 156, 660, 172))
    for i in range(8):
        y = 100 + 54 * i
        a[y - 25:y + 25, 138:682] = np.asarray(swords[i % 4])
    save(58, a)


def nine_of_cups():
    a = load(44)
    box = (384, 356, 474, 449)
    cup = a[box[1]:box[3], box[0]:box[2]]
    lit = cup.astype(int).sum(2) > 190
    yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]]
    lit &= (yy < 428) | ((xx > 402) & (xx < 446))           # the cup, and not the shelf it stands on
    m = Image.fromarray((lit * 255).astype("uint8")).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(3))
    im = Image.fromarray(a)
    for x, y in (120, 779), (652, 776):
        im.paste(Image.fromarray(cup), (x, y), m)
    save(44, np.asarray(im))


if __name__ == "__main__":
    three_of_pentacles(), five_of_pentacles(), nine_of_swords(), nine_of_cups()
