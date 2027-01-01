"""The words, from the Atari 2600 cartridge ARCANON grew out of.

    python3 tools/words.py [../arcanon-2600]

Writes src/core/words.json: the cards, the spreads, 780 readings and what the
cartridge's three readers say. Also tests/cases.json: readings with what the cartridge's
own Python says of them, for tests/core.test.ts to compare. And src/core/short.json:
the plain meanings that the librarian reads, from words/cards.txt.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CART = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "arcanon-2600")
sys.path.insert(0, os.path.join(CART, "tools"))
import web_data  # noqa: E402

for path, what in (("src/core/words.json", web_data.data()), ("tests/cases.json", web_data.cases(600))):
    with open(os.path.join(HERE, path), "w") as f:
        json.dump(what, f, ensure_ascii=False, indent=0 if "words" in path else None)
        f.write("\n")

with open(os.path.join(HERE, "words", "cards.txt"), encoding="utf8") as f:
    short = [[s.strip() for s in line.split(" | ")] for line in re.findall(r"^short: (.*)$", f.read(), re.M)]
assert len(short) == 78 and all(len(s) == 2 for s in short)
with open(os.path.join(HERE, "src", "core", "short.json"), "w", encoding="utf8") as f:
    json.dump(short, f, ensure_ascii=False, indent=0)
    f.write("\n")
