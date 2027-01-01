"""The welcome page's and the table's pictures, cut from the paintings in art/raw/welcome/ to public/art/.

    python3 tools/welcome.py
"""
import os

from PIL import Image

import readers

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, OUT = os.path.join(HERE, "art", "raw", "welcome"), os.path.join(HERE, "public", "art")


def cut(name, box, size, out, quality=84):
    Image.open(os.path.join(RAW, name)).convert("RGB").crop(box).resize(size, Image.LANCZOS).save(os.path.join(OUT, out), quality=quality)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cut("seat.png", (48, 52, 1616, 882), (1568, 830), "seat.webp")
    cut("seat.png", (706, 52, 1536, 882), (830, 830), "seat-tall.webp")
    cut("seat.png", (48, 52, 1616, 875), (1200, 630), "card.jpg", 86)
    cut("wagon.png", (48, 42, 1616, 884), (1568, 842), "wagon.webp")
    for who in "cheeky", "warm", "mysterious", *readers.WHO:
        p = os.path.join(RAW, who + ".png")
        if os.path.exists(p):
            os.makedirs(os.path.join(OUT, "small"), exist_ok=True)
            cut(who + ".png", (150, 60, 874, 784), (144, 144), "small/" + who + ".webp", 80)
            cut(who + ".png", (48, 40, 972, 964) if who in readers.WHO else (40, 20, 984, 964), (720, 720), who + ".webp")
