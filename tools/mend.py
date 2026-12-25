"""Small repairs to paintings that were right but for the counting: art/raw/NN-SEED.png to NN-SEEDm.png.

    python3 tools/mend.py

Nothing new is drawn. A coin too many is covered with the colour round it, and
swords and cups that are missing are copies of the ones in the same picture.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "raw")


def load(n, seed=21):
    return np.asarray(Image.open(os.path.join(RAW, f"{n}-{seed}.png")).convert("RGB")).copy()


def save(n, a, seed=21):
    Image.fromarray(np.asarray(a)).save(os.path.join(RAW, f"{n}-{seed}m.png"))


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


def lift(a, box, shape=None, far=70, plain=None):
    """Something cut out of a plain ground, with its outline: whatever is unlike the colour of the corner, or of the plain box."""
    x0, y0, x1, y1 = box
    p = a[y0:y1, x0:x1]
    q = a[plain[1]:plain[3], plain[0]:plain[2]] if plain else p[:6, :6]
    ground = np.median(q.reshape(-1, 3), axis=0)
    m = Image.fromarray(((np.abs(p.astype(int) - ground).sum(2) > far) * 255).astype("uint8"))
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    if shape:
        k = Image.new("L", m.size, 0)
        ImageDraw.Draw(k).polygon([(x - x0, y - y0) for x, y in shape], fill=255)
        m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(k)))
    out = Image.fromarray(p).convert("RGBA")
    out.putalpha(m)
    return out


def small(im, by):
    return im.resize((round(im.width * by), round(im.height * by)), Image.LANCZOS)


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


def five_of_cups():
    a = load(40, 43)
    cup = lift(a, (66, 916, 312, 1106), [(66, 990), (116, 918), (148, 930), (176, 954), (202, 984), (204, 1008), (222, 1040), (306, 1066), (300, 1104), (236, 1104), (130, 1070), (70, 1022)])
    im, cup = Image.fromarray(a), small(cup, .8).transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(cup, (352, 1018), cup)
    save(40, im, 43)


def eight_of_cups():
    a = load(43, 42)
    a0 = a.copy()
    plain = (100, 760, 180, 1100)
    foot = small(lift(a, (186, 924, 416, 1108), plain=plain), .66)
    q = a[plain[1]:plain[3], plain[0]:plain[2]].reshape(-1, 3)
    rng = np.random.default_rng(1)
    h, w = a.shape[:2]
    grain = Image.fromarray(q[rng.integers(0, len(q), (h, w))]).filter(ImageFilter.GaussianBlur(.8))
    cloud = Image.fromarray(rng.integers(0, 255, (h // 24, w // 24), dtype="uint8")).resize((w, h), Image.BICUBIC)
    new = np.asarray(grain) + (np.asarray(cloud)[..., None] / 255 - .5) * 14
    ink = np.abs(a.astype(int) - np.median(q, axis=0)).sum(2) < 110      # the plain part of the hill
    yy, xx = np.mgrid[:h, :w]
    cups = (yy > 624) & (yy < 1112) & (xx > 184) & (xx < 678) & ((yy > 640) | (xx > 222))
    soft = np.asarray(Image.fromarray((cups * 255).astype("uint8")).filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(16))) / 255
    much = np.where(cups, 1, soft * ink)[..., None]
    a = np.clip(a * (1 - much) + new * much, 0, 255).astype("uint8")
    im = Image.fromarray(a)
    for x in range(4):
        im.paste(foot, (106 + 154 * x, 966), foot)
    top = small(lift(a0, (186, 624, 416, 812), [(190, 650), (222, 629), (416, 629), (416, 775), (346, 790), (340, 808), (250, 808), (246, 790), (190, 775)], plain=plain), .66)
    for x in range(4):
        im.paste(top, (106 + 154 * x, 966 - 92), top)
    save(43, im, 42)


def ten_of_cups():
    a = load(45, 42)
    cup = lift(a, (384, 244, 454, 297), far=60)
    for box in (112, 332, 176, 386), (202, 280, 268, 334), (292, 250, 366, 303), (384, 244, 456, 296), (474, 250, 548, 303), (566, 280, 632, 332), (656, 326, 716, 384):
        def sky(xx, yy):
            return (xx - 415) ** 2 + (yy - 735) ** 2 > 441 ** 2
        cover(a, box, (100, 120, 700, 220), sky)
    im = Image.fromarray(a)
    for i in range(10):
        t = np.radians(-45 + 10 * i)
        c = cup.rotate(-np.degrees(t), Image.BICUBIC, expand=True)
        im.paste(c, (round(415 + 461 * np.sin(t) - c.width / 2), round(735 - 461 * np.cos(t) - c.height / 2)), c)
    save(45, im, 42)


def six_of_pentacles():
    a = load(69, 43)
    rng = np.random.default_rng(1)
    for y in range(74, 216):
        l, r = a[y, 338:347].mean(0), a[y, 482:491].mean(0)
        t = np.linspace(0, 1, 140)[:, None]
        a[y, 346:486] = np.clip(l * (1 - t) + r * t + rng.normal(0, 3, (140, 1)), 0, 255)
    save(69, a, 43)


def five_of_wands():
    a = load(26)
    k = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(k).polygon([(652, 284), (694, 284), (694, 306), (572, 516), (540, 516), (540, 500)], fill=255)
    k = np.asarray(k) > 0
    cover(a, (536, 280, 698, 520), (330, 150, 640, 270), lambda xx, yy: k[yy, xx])
    save(26, a)


def ten_of_wands():
    a = load(31, 51)
    for x, y, dx, dy in ((740, 610, 9, -2), (711, 695, 5, 9)):
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
        a[(xx - x) ** 2 + (yy - y) ** 2 < 16 ** 2] = (14, 10, 46)
        r = 20
        cover(a, (x + dx - r, y + dy - r, x + dx + r, y + dy + r), (640, 480, 740, 540), disc(x + dx, y + dy, r))
    for x, y, r in ((750, 629, 11), (739, 591, 3)):
        cover(a, (x - r, y - r, x + r, y + r), (640, 480, 740, 540), disc(x, y, r))
    save(31, a, 51)


def five_of_swords():
    a = load(54, 43)
    sword = lift(a, (566, 920, 786, 1124), [(576, 940), (590, 927), (628, 962), (672, 957), (694, 964), (692, 984), (666, 1002), (784, 1104), (774, 1120), (745, 1110), (640, 1026), (606, 1030), (589, 1014), (598, 999), (618, 995), (576, 956)], plain=(400, 1080, 440, 1110)).rotate(42, Image.BICUBIC, expand=True)
    im = Image.fromarray(a)
    im.paste(sword, (418 - sword.width // 2, 1072 - sword.height // 2), sword)
    save(54, im, 43)


def seven_of_swords():
    """One sword had two blades."""
    a = load(56)
    k = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(k).polygon([(684, 780), (682, 850), (672, 910), (650, 975), (632, 960), (655, 880), (672, 782)], fill=255)
    a[np.asarray(k) > 0] = (14, 10, 46)
    save(56, a)


def eight_of_swords():
    a = load(57, 53)
    sword = Image.fromarray(a).convert("RGBA")
    k = Image.new("L", sword.size, 0)
    d = ImageDraw.Draw(k)
    d.ellipse((107, 414, 133, 441), fill=255)
    d.polygon([(112, 432), (128, 432), (129, 493), (145, 492), (147, 500), (133, 505), (133, 890), (120, 945), (107, 890), (107, 505), (93, 500), (95, 492), (111, 493)], fill=255)
    sword.putalpha(k.filter(ImageFilter.MinFilter(3)))
    sword = sword.crop((88, 410, 152, 950))
    im = Image.fromarray(a)
    for x in 160, 594:
        im.paste(sword, (x - 32, 410 + 48), sword)
    save(57, im, 53)


def ten_of_swords():
    """A hard black sky, in the pack's violet."""
    a = load(59)
    rng = np.random.default_rng(1)
    dark = (a.max(2) < 34) & (np.mgrid[:a.shape[0], :a.shape[1]][0] < 420)
    a[dark] = np.clip(np.array([61, 33, 82]) + rng.normal(0, 4, (int(dark.sum()), 1)), 0, 255)
    save(59, a)


if __name__ == "__main__":
    three_of_pentacles(), five_of_pentacles(), nine_of_swords(), nine_of_cups()
    five_of_cups(), eight_of_cups(), ten_of_cups(), six_of_pentacles(), five_of_wands()
    ten_of_wands(), five_of_swords(), seven_of_swords(), eight_of_swords(), ten_of_swords()
