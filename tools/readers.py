"""The portraits of the readers who came later, in the same look as the first three.

    python3 tools/readers.py [--seed 7] [NAME ...]

With no name it paints everybody who is not in art/raw/welcome/ yet. Then tools/welcome.py cuts them.
"""
import argparse, os, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(HERE, "art", "raw", "welcome")
LOOK = ("Hand-pulled linocut print portrait, head and shoulders, facing us, bold carved lines and gouge marks, flat inks in only five colours: deep violet, midnight blue, "
        "warm gold, coral red and cream paper. Plain flat deep violet background. {who}. An invented character, funny and friendly, filling the square picture. "
        "No text, no letters, no numbers, no signature, no border.")
WHO = {
    "straight": "A calm middle-aged librarian with short neat hair and round glasses and a plain buttoned jacket, holding up one plain playing card, a small polite smile",
    "pirate": "A weathered cheerful pirate captain with a big beard, a wide three-cornered hat and one gold earring, a green parrot in gold and coral on the shoulder, holding a brass telescope",
    "bard": "A proud slender stage actor with a pointed beard and cream pale face paint, in a wide white pleated ruff and a velvet doublet with a feathered cap, chin lifted and eyes closed, one hand on the heart and the other raised holding a feather quill",
    "bubble": "A beaming young grown-up woman with two high buns, star-shaped earrings and heart-shaped sunglasses pushed up, a fluffy jacket, blowing one big round bubble of bubble gum, both hands waving",
    "professor": "A very old round-faced professor, quite bald on top with enormous fluffy white side whiskers, tiny spectacles at the end of the nose, a bow tie and a tweed jacket, holding an open thick book and lifting one finger",
    "politician": "A beaming stout woman politician of sixty with short tidy silver hair and big pearl earrings, a smart jacket with a big round rosette on the lapel, a very wide smile, both thumbs up, a microphone in front",
    "noir": "A tired detective in a wide-brimmed hat and a turned-up raincoat collar, half the face in shadow, striped light from a window blind across the coat, holding a steaming paper cup of coffee",
    "grandma": "A very old loving grandmother with curly white hair, big round glasses and a knitted cardigan with flowers, holding out a plate piled with biscuits",
    "sportscaster": "An overexcited sports commentator with a big headset and microphone at the mouth, a loud checked jacket, mouth wide open shouting, both fists in the air",
    "robot": "A square tin robot with rivets, round lamp eyes, a slot for a mouth and one bent aerial, holding up one playing card between metal pincers, very serious",
    "dj": "A cool relaxed night-time radio host with closed eyes and big headphones, a shirt covered with stars and planets, leaning towards an old round radio microphone, one record held under the arm",
}
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("who", nargs="*"); a.add_argument("--seed", type=int, default=7); o = a.parse_args()
    for n in o.who or [n for n in WHO if not os.path.exists(os.path.join(RAW, n + ".png"))]:
        p = os.path.join(RAW, n + ".png")
        r = subprocess.run(["limn", "generate", LOOK.format(who=WHO[n]), "-m", "flux-2-klein-4b", "-s", "1024x1024", "--seed", str(o.seed), "-o", p], capture_output=True, text=True, timeout=400)
        print(n, "painted" if os.path.exists(p) and not r.returncode else "FAILED " + (r.stderr or r.stdout)[-300:], flush=True)
