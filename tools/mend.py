"""Small repairs to paintings that were right but for the counting: art/raw/NN-SEED.png to NN-SEEDm.png.

    python3 tools/mend.py

Nothing new is drawn. A coin too many is covered with the colour round it, and
swords and cups that are missing are copies of the ones in the same picture.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "raw")


def load(n, seed=21, pack=""):
    return np.asarray(Image.open(os.path.join(RAW, pack, f"{n}-{seed}.png")).convert("RGB")).copy()


def save(n, a, seed=21, pack=""):
    Image.fromarray(np.asarray(a)).save(os.path.join(RAW, pack, f"{n}-{seed}m.png"))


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


# ---- Small Hours. Its ground is black, so a stick or a cup can be cut out by its brightness.
def bright(a, box, over=60, shape=None):
    x0, y0, x1, y1 = box
    p = a[y0:y1, x0:x1]
    m = Image.fromarray(((p.max(2) > over) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    if shape:
        k = Image.new("L", m.size, 0)
        ImageDraw.Draw(k).polygon([(x - x0, y - y0) for x, y in shape], fill=255)
        m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(k)))
    out = Image.fromarray(p).convert("RGBA")
    out.putalpha(m)
    return out


def hours_sun():
    a = load(19, pack="hours")
    for x, y, r in (158, 140, 54), (680, 140, 78):
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
        a[disc(x, y, r)(xx, yy)] = np.median(a[230:310, 70:150].reshape(-1, 3), axis=0)
    save(19, a, pack="hours")


def hours_five_of_wands():
    stick = bright(load(30, pack="hours"), (236, 215, 266, 1036)).crop((0, 0, 30, 420))
    im = Image.fromarray(load(26, pack="hours"))
    im.paste(stick, (400, 215), stick)
    save(26, im, pack="hours")


def hours_nine_of_wands():
    a = load(30, pack="hours")
    im = Image.fromarray(a)
    for box, x in ((102, 230, 134, 1040), 48), ((678, 230, 710, 1040), 730):
        stick = bright(a, box)
        im.paste(stick, (x, 230), stick)
    save(30, im, pack="hours")


def hours_five_of_cups():
    a = load(40, pack="hours")
    im = Image.fromarray(a)
    cup = bright(a, (78, 900, 212, 1030), 45, [(80, 960), (82, 925), (100, 908), (140, 910), (180, 945), (204, 965), (204, 990), (180, 1025), (150, 1022), (100, 985)])
    im.paste(cup, (72, 1022), cup)
    save(40, im, pack="hours")


def hours_seven_of_cups():
    a = load(42, pack="hours")
    im = Image.fromarray(a)
    x0, y0, x1, y1 = 362, 325, 496, 455
    p = a[y0:y1, x0:x1].astype(int)
    m = Image.fromarray(((p[..., 0] - p[..., 2] > 12) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    cup = Image.fromarray(a[y0:y1, x0:x1]).convert("RGBA")
    cup.putalpha(m)
    im.paste(cup, (x0, 535), cup)
    save(42, im, pack="hours")


def hours_eight_of_cups():
    a = load(43, pack="hours")
    im = Image.fromarray(a)
    for x0, x1 in (165, 400), (450, 690):
        cup = bright(a, (x0, 618, x1, 768), 45)
        im.paste(cup, (x0, 618 - 143), cup)
    save(43, im, pack="hours")


def hours_nine_of_cups():
    """Six on the shelf and three on the bench."""
    a = load(44, pack="hours")
    im = Image.fromarray(a)
    cup = small(bright(a, (360, 238, 452, 362), 45), .9)
    for x in 105, 192, 700:
        im.paste(cup, (x - cup.width // 2, 862 - cup.height), cup)
    save(44, im, pack="hours")


def hours_ten_of_cups():
    """Ten along the rainbow, all copies of the one at the top."""
    a = load(45, pack="hours")
    cup = bright(a, (380, 100, 450, 172), 45)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    r = np.hypot(xx - 415, yy - 596)
    a[(r > 431) & (r < 510) & (yy < 330)] = np.median(a[60:90, 380:450].reshape(-1, 3), axis=0)
    im = Image.fromarray(a)
    for i in range(10):
        t = -50 + i * 100 / 9
        layer = Image.new("RGBA", im.size)
        layer.paste(cup, (380, 100))
        layer = layer.rotate(-t, Image.BICUBIC, center=(415, 596))
        im.paste(layer, (0, 0), layer)
    save(45, im, pack="hours")


def hours_six_of_swords():
    a = load(55, pack="hours")
    for y0, y1 in (556, 662), (752, 856):
        a[y0:y1, 412:450] = a[y0:y1, 374:412].copy()
    save(55, a, pack="hours")


def hours_nine_of_swords():
    """Six over the bed became nine, closer together."""
    a = load(58, pack="hours")
    im = Image.fromarray(a)
    edge = [(138, -22), (196, -20), (200, -36), (228, -36), (228, -14), (690, -24), (690, 0), (600, 14), (400, 26), (228, 20), (224, 38), (198, 36), (196, 16), (138, 14)]
    swords = [bright(a, (130, y - 42, 700, y + 42), 45, [(x, y + d) for x, d in edge]) for y in (122, 197, 280, 363, 445)]
    b = a.copy()
    b[52:492, 128:700] = np.median(a[60:76, 300:360].reshape(-1, 3), axis=0)
    im = Image.fromarray(b)
    for x in 188, 644:                  # what they hang on
        ImageDraw.Draw(im).line((x, 50, x, 530), fill=(120, 88, 34), width=4)
    for k in range(8):
        im.paste(swords[k % 5], (130, 98 + 53 * k - 42), swords[k % 5])
    save(58, im, pack="hours")


def coin(a, x, y, r):
    out = Image.fromarray(a[y - r:y + r, x - r:x + r]).convert("RGBA")
    k = Image.new("L", (r * 8, r * 8), 0)
    ImageDraw.Draw(k).ellipse((2, 2, r * 8 - 3, r * 8 - 3), fill=255)
    out.putalpha(k.resize(out.size, Image.LANCZOS))
    return out


def put(im, c, x, y):
    im.paste(c, (x - c.width // 2, y - c.height // 2), c)


def hours_three_of_pentacles():
    a = load(66, pack="hours")
    cover(a, (366, 315, 470, 419), (370, 425, 470, 485), disc(418, 367, 50))
    save(66, a, pack="hours")


def hours_five_of_pentacles():
    """Nine coins in the window, and four of them turned back into glass."""
    a = load(68, pack="hours")
    old = a.copy()
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    for x, y in (563, 367), (559, 452), (635, 427), (563, 539):
        m = disc(x, y, 46)(xx, yy)
        if y == 539:                    # behind the hood
            m &= (yy < 541) | ((old[..., 0].astype(int) - old[..., 2] > 45) & (yy < 585))
        cover(a, (x - 46, y - 46, x + 46, y + 46), (456, 398, 486, 472), lambda u, v, m=m, x=x, y=y: m[y - 46:y + 46, x - 46:x + 46])
    im = Image.fromarray(a)
    ImageDraw.Draw(im).line((561, 330, 561, 543), fill=(150, 125, 50), width=2)
    src = Image.fromarray(old)
    for x, y, r in (497, 340, 39), (633, 335, 39), (561, 249, 40), (494, 520, 38), (635, 520, 38):
        put(im, coin(old, x, y, r), x, y)
    save(68, im, pack="hours")


def hours_seven_of_pentacles():
    a = load(70, pack="hours")
    im = Image.fromarray(a)
    put(im, coin(a, 582, 358, 36), 584, 444)
    save(70, im, pack="hours")


def hours_eight_of_pentacles():
    a = load(71, pack="hours")
    im = Image.fromarray(a)
    put(im, small(coin(a, 174, 685, 41), .95), 406, 730)
    save(71, im, pack="hours")


def hours_ten_of_pentacles():
    a = load(73, pack="hours")
    im = Image.fromarray(a)
    for x in 137, 701:
        put(im, coin(a, x, 302, 53), x, 138)
    save(73, im, pack="hours")


# ---- Kitchen Table. Painted all over, so things are cut out along a line drawn by hand.
def cut(a, *shapes, hole=None):
    """What is inside the shapes, with soft edges, and its corner."""
    k = Image.new("L", (a.shape[1], a.shape[0]), 0)
    d = ImageDraw.Draw(k)
    for shape in shapes:
        d.polygon(shape, fill=255)
    if hole:
        d.polygon(hole, fill=0)
    out = Image.fromarray(a).convert("RGBA")
    out.putalpha(k.filter(ImageFilter.GaussianBlur(.8)))
    box = k.getbbox()
    return out.crop(box), box[:2]


def kitchen_wands():
    a, b = load(26, 32, "kitchen"), load(27, 33, "kitchen")
    im = Image.fromarray(a)
    stick, _ = cut(b, [(722, 326), (740, 326), (740, 740), (722, 740)])
    im.paste(stick, (421, 110), stick)
    save(26, im, 32, "kitchen")
    im = Image.fromarray(b)
    stick, at = cut(b, [(722, 326), (740, 326), (741, 990), (721, 990)])
    im.paste(stick, (at[0] - 58, at[1]), stick)
    save(27, im, 33, "kitchen")


def kitchen_ten_of_wands():
    """Three logs fewer. The hill beside them is moved over."""
    a = load(31, 21, "kitchen")
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    near = lambda pts, r: np.any([np.hypot(xx - x, yy - y) < r for x, y in pts], 0)
    keep = near([(731, 643), (682, 663), (708, 681), (646, 695), (681, 704), (656, 735), (693, 730), (637, 767), (671, 767), (717, 752)], 23)
    gone = near([(747, 675), (751, 734), (731, 708)], 30) & ~keep & (xx > 690) & (xx < 778)
    k = Image.fromarray((gone * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.5))
    hill = np.roll(a, -46, 1)
    save(31, Image.composite(Image.fromarray(hill), Image.fromarray(a), k), 21, "kitchen")


def kitchen_five_of_cups():
    a = load(40, 32, "kitchen")
    im = Image.fromarray(a)
    cup, at = cut(a, [(75, 948), (95, 944), (150, 946), (172, 955), (185, 985), (184, 1015), (172, 1036), (158, 1046), (140, 1044), (90, 1034), (72, 1030), (66, 990)])
    shade = Image.new("L", im.size, 0)
    ImageDraw.Draw(shade).ellipse((255, 1085, 385, 1130), fill=110)
    im.paste((88, 38, 34), (0, 0), shade.filter(ImageFilter.GaussianBlur(7)))
    im.paste(cup, (at[0] + 205, at[1] + 75), cup)
    save(40, im, 32, "kitchen")


def kitchen_eight_of_cups():
    """A cup more on each pile, sitting in the one that was the top."""
    a = load(43, 33, "kitchen")
    im = Image.fromarray(a)
    bowl = [(154, 646), (170, 630), (215, 618), (274, 615), (335, 618), (380, 630), (394, 646), (388, 665), (375, 710), (340, 755), (310, 775), (240, 775), (205, 755), (170, 705), (160, 668)]
    handle = [(160, 655), (135, 636), (112, 645), (107, 670), (122, 705), (150, 728), (185, 735)]
    hole = [(158, 674), (140, 655), (126, 664), (128, 684), (145, 705), (166, 714)]
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    for turn in (lambda x: x), (lambda x: 850 - x):
        t = lambda shape: [(turn(x), y) for x, y in shape]
        cup, at = cut(a, t(bowl), t(handle), hole=t(hole))
        im.paste(cup, (at[0], at[1] - 133), cup)
        lip = 646 + 17 * np.sqrt(np.clip(1 - ((xx - turn(274)) / 108) ** 2, 0, None))
        front = (yy > lip) & (yy < 780) & (abs(xx - turn(274)) < 122)
        b = np.asarray(im).copy()
        b[front] = a[front]
        im = Image.fromarray(b)
    save(43, im, 33, "kitchen")


def golden(a, box, over=20, foot=None):
    x0, y0, x1, y1 = box
    p = a[y0:y1, x0:x1].astype(int)
    m = Image.fromarray(((p[..., 0] - p[..., 2] > over) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    m = np.asarray(m).copy()
    if foot:                            # nothing beside the foot: where it begins, its middle, and half its width
        y, x, w = foot
        m[y:, :x - w] = m[y:, x + w:] = 0
        m[:3] = 0
    out = Image.fromarray(a[y0:y1, x0:x1]).convert("RGBA")
    out.putalpha(Image.fromarray(m))
    return out


def kitchen_nine_of_cups():
    a = load(44, 33, "kitchen")
    im = Image.fromarray(a)
    cup = golden(a, (376, 216, 466, 308), 62, (72, 55, 21))
    for x, foot in (130, 893), (690, 873):
        im.paste(cup, (x - 45, foot - 92), cup)
    save(44, im, 33, "kitchen")


def kitchen_ten_of_cups():
    a = load(45, 33, "kitchen")
    cup = golden(a, (466, 42, 520, 102), 30, (46, 27, 14))
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    d, t = np.hypot(xx - 415, yy - 781), np.degrees(np.arctan2(xx - 415, 781 - yy))
    band = (d > 664) & (d < 775) & (abs(t) < 24)
    gold = (d > 690) & band & (a[..., 0].astype(int) - a[..., 2] > 45)
    full = np.zeros(4800, bool)         # which directions have a cup in them, in hundredths of a degree
    at = np.clip(((t + 24) * 100).astype(int), 0, 4799)
    full[at[gold]] = True
    full = np.convolve(full, np.ones(91), "same") > 0
    b = np.asarray(Image.fromarray(a)).copy()
    todo = band & full[at]
    for turn in sorted((k * side / 5 for k in range(8, 90) for side in (1, -1)), key=abs):    # the sky and the rainbow's edge from beside each cup
        w = np.asarray(Image.fromarray(a).rotate(turn, Image.BICUBIC, center=(415, 781)))
        free = todo & ~full[np.clip(((t + turn + 24) * 100).astype(int), 0, 4799)]
        b[free] = w[free]
        todo &= ~free
    im = Image.fromarray(np.ascontiguousarray(b))
    for i in range(10):
        layer = Image.new("RGBA", im.size)
        layer.paste(cup, (415 - 27, 40))
        layer = layer.rotate(27 - i * 6, Image.BICUBIC, center=(415, 781))
        im.paste(layer, (0, 0), layer)
    save(45, im, 33, "kitchen")


def kitchen_swords():
    a = load(56, 33, "kitchen")
    im = Image.fromarray(a)
    px = [(612, 440), (625, 424), (640, 432), (641, 505), (655, 511), (655, 518), (639, 519), (643, 688), (612, 688), (609, 520), (590, 517), (590, 508), (612, 505)]
    sword, at = cut(a, [(x / .9625, y / .658) for x, y in px])
    im.paste(sword, (at[0] - 560, at[1]), sword)
    save(56, im, 33, "kitchen")

    a = load(57, 31, "kitchen")
    im = Image.fromarray(a)
    sword, at = cut(a, [(256, 512), (272, 512), (274, 552), (290, 556), (290, 568), (274, 572), (272, 948), (264, 962), (256, 948), (254, 572), (238, 568), (238, 556), (254, 552)])
    im.paste(sword, (at[0] + 43, at[1]), sword)
    save(57, im, 31, "kitchen")

    a = load(58, 33, "kitchen")
    im = Image.fromarray(a)
    px = [(930, 280), (935, 262), (950, 266), (1018, 262), (1022, 240), (1036, 240), (1040, 262), (1200, 270), (1380, 272), (1462, 262), (1450, 285), (1380, 305), (1260, 310), (1038, 300), (1036, 318), (1022, 316), (1020, 298), (950, 296), (935, 300)]
    sword, at = cut(a, [((x - 806) / .9625, y / 1.2308) for x, y in px])
    for y in 52, 168, 278, 375:
        im.paste(sword, (at[0], at[1] + y - 228), sword)
    save(58, im, 33, "kitchen")


def kitchen_pentacles():
    a = load(70, 33, "kitchen")
    im = Image.fromarray(a)
    put(im, coin(a, 325, 426, 47), 326, 523)
    save(70, im, 33, "kitchen")

    a = load(71, 21, "kitchen")
    im = Image.fromarray(a)
    put(im, coin(a, 182, 710, 54), 182, 820)
    b = np.asarray(im).copy()
    b[797:, 201:] = a[797:, 201:]       # behind the table
    save(71, b, 21, "kitchen")


def hours_eight_of_wands():
    a = load(29, 32, "hours")
    im = Image.fromarray(a)
    stick = bright(a, (30, 30, 580, 325), 50, [(30, 290), (560, 8), (580, 60), (40, 325)])
    stick = stick.crop((0, 100, 550, 295))      # what would stick out at the top is left off
    im.paste(stick, (30, 30), stick)
    save(29, im, 32, "hours")


def hours_ten_of_wands():
    """Seventeen logs, and seven gone into the dark."""
    a = load(31, pack="hours")
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    keep = np.any([((xx - x) / 16.5) ** 2 + ((yy - y) / 19.5) ** 2 < 1 for x, y in
                   ((677, 569), (628, 599), (658, 599), (689, 599), (590, 628), (620, 629), (647, 632), (567, 663), (597, 661), (624, 670))], 0)
    k = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(k).polygon([(667, 542), (762, 560), (762, 690), (640, 693), (641, 651), (663, 645), (663, 617), (667, 615)], fill=255)
    a[(np.asarray(k) > 0) & ~keep] = np.median(a[700:760, 720:780].reshape(-1, 3), axis=0)
    save(31, a, pack="hours")


def hours_swords():
    a = load(54, 32, "hours")
    im = Image.fromarray(a)
    px = [(118, 170), (135, 143), (160, 150), (170, 185), (245, 262), (262, 268), (310, 246), (328, 255), (320, 275), (275, 292), (450, 455), (478, 533), (430, 505), (250, 315),
          (205, 362), (190, 355), (200, 325), (235, 300), (160, 205), (135, 200)]
    sword, _ = cut(a, [(50 + x * .611, 900 + y * .4028) for x, y in px])
    sword = small(sword.rotate(35.5, Image.BICUBIC, expand=True), .78)
    sword = sword.crop(sword.getbbox())
    shade = Image.new("L", im.size, 0)
    shade.paste(sword.getchannel("A").point(lambda v: v * 3 // 5), (421 - sword.width // 2, 1149 - sword.height // 2))
    im.paste((20, 14, 6), (0, 0), shade.filter(ImageFilter.GaussianBlur(3)))
    im.paste(sword, (421 - sword.width // 2, 1143 - sword.height // 2), sword)
    save(54, im, 32, "hours")

    a = load(57, 31, "hours")
    im = Image.fromarray(a)
    sword, at = cut(a, [(254, 497), (263, 490), (272, 497), (271, 508), (274, 544), (282, 545), (282, 553), (274, 555), (273, 1015), (264, 1084), (260, 1084), (252, 1015),
                        (251, 555), (244, 553), (244, 545), (252, 544), (256, 508)])
    for x in 57, 249:                   # these two stand in front
        im.paste(sword, (at[0] + x, at[1] + 35), sword)
    save(57, im, 31, "hours")

    a = load(59, 32, "hours")
    im = Image.fromarray(a)
    sword, at = cut(a, [(683, 345), (690, 334), (697, 345), (697, 427), (720, 428), (721, 437), (698, 440), (696, 860), (678, 862), (679, 440), (660, 438), (660, 428), (683, 428)])
    im.paste(sword, (at[0] + 58, at[1]), sword)
    save(59, im, 32, "hours")

    a = load(56, pack="hours")
    im = Image.fromarray(a)
    px = [(1709, 388), (1714, 379), (1724, 379), (1730, 388), (1727, 398), (1728, 545), (1745, 548), (1745, 558), (1728, 558), (1725, 740), (1716, 782), (1707, 740), (1708, 560),
          (1690, 558), (1690, 549), (1709, 545), (1711, 398)]
    sword, at = cut(a, [((x - 1212) * 1.387, y * 1.387) for x, y in px])
    im.paste(sword, (at[0] - 608, at[1]), sword)
    save(56, im, pack="hours")

if __name__ == "__main__":
    three_of_pentacles(), five_of_pentacles(), nine_of_swords(), nine_of_cups()
    five_of_cups(), eight_of_cups(), ten_of_cups(), six_of_pentacles(), five_of_wands()
    ten_of_wands(), five_of_swords(), seven_of_swords(), eight_of_swords(), ten_of_swords()
    hours_sun(), hours_five_of_wands(), hours_nine_of_wands(), hours_five_of_cups()
    hours_seven_of_cups(), hours_eight_of_cups(), hours_nine_of_cups(), hours_ten_of_cups()
    hours_six_of_swords(), hours_nine_of_swords()
    hours_three_of_pentacles(), hours_five_of_pentacles(), hours_seven_of_pentacles()
    hours_eight_of_pentacles(), hours_ten_of_pentacles()
    kitchen_wands(), kitchen_ten_of_wands(), kitchen_five_of_cups(), kitchen_eight_of_cups(), kitchen_nine_of_cups()
    kitchen_ten_of_cups(), kitchen_swords(), kitchen_pentacles()
    hours_eight_of_wands()
    hours_ten_of_wands()
    hours_swords()
