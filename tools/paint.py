"""The packs: what each card shows, and the painting of it.

    python3 tools/paint.py [--pack linocut] [--seed 21] [--out art/raw] [CARD ...]

A card is its number, 0 to 77, or "back". With none given it paints every card
that is not in OUT yet. `limn` sends the words to an image model. tools/pack.py
then trims the pictures and makes public/cards/PACK/.

There is a pack for each reader: linocut (Sideshow, the cheeky one), kitchen
(Kitchen Table, the warm one) and hours (Small Hours, the mysterious one). They
show the same scenes.

The scenes are the old ones, told our own way, and they match the readings: if
the words mention a cat, there is a cat. Models count badly, so a card with
several of something says how they are arranged, and every one is counted by eye.
"""
import argparse, os, subprocess, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL, SIZE = "flux-2-klein-4b", "832x1216"
SKY = {"major": "deep violet night sky", "wands": "warm coral red sky", "cups": "midnight blue sky", "swords": "pale cream sky", "pentacles": "warm gold sky"}
LOOK = ("Hand-pulled linocut print, bold carved lines and gouge marks, flat inks in only five colours: deep violet, midnight blue, warm gold, coral red and cream paper. "
        "{sky}. {folk}One clear scene with only what is described and nothing added, large simple shapes that read at a small size, "
        "tall upright print with a plain cream paper margin all round. No text, no letters, no numbers, no signature.")

# The packs that fill the card to its edges, with a colour of their own for each suit.
FULL = "{folk}One clear scene with only what is described and nothing added, large simple shapes that read at a small size, tall upright picture, the painted background fills the whole frame to every edge. No border, no white background, no text, no letters, no numbers, no signature."
LOOKS = {
    "linocut": (LOOK, SKY, {}),
    "kitchen": ("Warm painted storybook illustration in gouache, soft round shapes, visible brush strokes, gentle golden light, colours of honey, apricot, rust red, moss green and cream. {sky}. " + FULL,
                {"major": "dusky plum and rose evening sky", "wands": "glowing apricot sunset sky", "cups": "soft blue evening sky", "swords": "pale misty green-grey sky", "pentacles": "honey gold harvest sky"},
                {"coral red": "rust red", "coral": "rust red"}),
    "hours": ("Fine gold ink drawing on black paper, delicate engraved lines and tiny dots, plain black reaching all four edges of the picture, touches of silver, moonlit, secret and elegant. Everything is black, gold, silver and one wash of colour: {sky}. " + FULL,
              {"major": "deep violet", "wands": "deep ember red", "cups": "deep teal", "swords": "cold steel blue", "pentacles": "deep moss green"},
              {"coral red": "silver", "coral": "dark", "golden sun": "gold sun"}),
}
BACKS = {
    "kitchen": "A symmetrical playing card back pattern like a painted plate and tablecloth, one big eight-petalled flower in the middle, leaves, teacups and little hearts around it in rings, a warm red cloth behind reaching every edge, no people",
    "hours": "A symmetrical playing card back pattern, one large open eye inside an eight-pointed star filling the middle, long fine rays and dotted circles spreading to every edge, phases of the moon around it, moths in the corners, no people",
}

SCENES = {
    # the 22
    0: "A cheerful young traveller in a feathered cap and coral tunic, a small bundle on a stick over one shoulder, strides towards the edge of a tall cliff while looking up at the sky, one small white dog tugging at the back of the tunic, huge golden sun low behind, sea of cloud far below",
    1: "A smiling conjuror stands behind a wooden table, one arm raised high holding a short wand, the other hand pointing down, on the table one cup, one short sword, one gold coin and one stick with leaves, roses hanging above",
    2: "A calm woman in long blue robes and a crescent moon headdress sits very still between two tall pillars, one dark and one pale, a closed scroll in her lap, a finger to her lips, a curtain of pomegranates behind her",
    3: "A kind round queen in a flowing coral dress reclines on cushions in a field of tall wheat, a crown of stars, a basket of fruit and a cake beside her, trees and weeds growing everywhere",
    4: "A stern old emperor with a long white beard and a gold crown sits square on an enormous stone chair carved with rams' heads, holding a sceptre, bare mountains behind",
    5: "An old teacher in tall three-tiered gold hat and heavy robes sits on a raised seat with one hand lifted, two students kneeling in front seen from behind, two crossed gold keys on the step",
    6: "Two people in long robes stand facing each other holding hands under one large apple tree, one great winged figure spreading its arms in the sun above them, a path that forks in two behind",
    7: "One proud driver in armour with a star on the chest stands alone in a square chariot under a starry canopy holding the reins, pulled by two sphinxes lying in front, one dark and one pale, looking in different directions",
    8: "A gentle woman in a cream robe with a garland of flowers in her hair rests her hand on the head of an enormous friendly lion that leans against her with closed eyes",
    9: "An old hermit in a long hooded cloak stands alone on a snowy hilltop at night holding up one lantern with a star shining inside it, a long staff in the other hand",
    10: "One huge golden wheel with eight spokes turning in the sky among clouds, a fox clinging to the left edge of the wheel, a hare sliding down the right edge of the wheel, an owl sitting on the very top, three animals in all",
    11: "A calm judge in coral robes sits facing us between two pillars, one hand holding an upright sword, the other hand holding a pair of golden scales with one feather in a pan",
    12: "A relaxed young person hangs upside down by one ankle from a wooden beam between two trees, the other leg bent behind the knee, hands behind the back, smiling, a golden glow round the head at the bottom of the picture",
    13: "A friendly skeleton in a long dark hooded cloak rides slowly on a pale horse, holding out one single rose, the sun rising between two far towers behind, flowers growing on the path",
    14: "One single calm angel with two large wings, alone, stands with one foot in a stream and one on the grass, holding a gold cup high in one hand and a gold cup low in the other hand, water streaming from the high cup down into the low cup, irises on the bank, a path to the hills",
    15: "A grinning goat-headed party host with curling horns and bat wings sits on a block holding a candle, two laughing old grown-ups in party clothes in front of him, on the left a tall old man with a long grey beard and on the right a tall old woman with grey hair in a bun, both with very loose chains hanging round their necks, grapes and wine, dark cave",
    16: "One tall stone tower on a rock struck by a huge golden lightning bolt, its crown-shaped top flying off, flames in the windows, bricks falling, two small figures leaping clear, waves below",
    17: "One single person alone in a long simple robe kneels at the edge of a still pool with both arms stretched out wide, a jug in the left hand pouring water into the pool, another jug in the right hand pouring water onto the grass, one enormous eight-pointed golden star above with small stars around it, a small bird in a tree",
    18: "A very large crescent moon with a sleepy face in profile fills the top half of the picture. Far below it two dark towers stand at the left and right edges with a winding path between them. In the lower half one small white dog and one small grey wolf sit on the path with their heads up, howling, and a crayfish climbs out of a pool at the bottom",
    19: "A huge smiling golden sun with a face and wavy rays above a brick wall with tall sunflowers, a happy child in a coral tunic riding a white pony in front with arms spread wide",
    20: "A great winged figure leans out of the clouds blowing one long golden trumpet, below three people climb out of stone boxes with their arms raised gladly, hills and sea behind",
    21: "A dancer in a flowing coral scarf and tunic leaps in the middle of one large oval wreath of green and gold leaves, a small animal in each corner of the picture: a lion, a bull, an eagle and an owl",
    # wands
    22: "One large hand reaches out of a cloud holding up one single thick wooden staff with fresh green leaves sprouting from it, small hills and a castle far below",
    23: "A traveller in a cloak stands on a castle wall seen from behind, a small globe in one hand, exactly two tall wooden staffs, one standing on the left and one on the right, sea and far hills beyond",
    24: "One person in a long cloak seen from behind stands on a clifftop and watches three small sailing ships far out at sea. Three tall bare wooden poles stand planted in the ground: two poles close together on the left of the person and one pole on the right",
    25: "Four tall wooden staffs stand in a row in a meadow holding up one long garland of flowers and bunting, two happy people dancing underneath with raised arms, a castle behind",
    26: "Five young people in a field argue cheerfully in a ring, all five waving a long wooden pole, so that five long poles cross in the air like a star, a half-collapsed tent behind them",
    27: "A proud rider wearing a leafy crown on a decorated horse holds up one pole with a wreath on top. Behind the horse five more plain wooden poles stand upright in a row, evenly spaced across the picture, and a few happy faces look up from below",
    28: "One determined person in odd shoes stands on top of a small hill holding a long wooden staff across the body with both hands, six other wooden staffs poke up from the bottom edge of the picture towards the hill",
    29: "Eight long plain wooden poles with little green leaves fly through the sky one above another, all parallel and all slanting the same way like the rungs of a ladder, evenly spaced from the top of the picture to the bottom, a small river valley and a little house far below",
    30: "A tired person with a bandage round the head stands in the middle leaning on one tall wooden pole. Behind them stand eight more plain wooden poles, four poles on the left side and four poles on the right side, evenly spaced",
    31: "A person bent forward under a heavy load walks towards the door of a small house, carrying on their back ten long straight wooden poles laid side by side in one flat row like a raft, ten round ends in a neat line",
    32: "A keen young person in a feathered hat stands in a desert with small pyramids behind, holding one tall wooden staff with both hands and gazing at the leaves at its top",
    33: "A knight in great big boots and a plumed helmet gallops on a rearing horse, holding one wooden staff like a banner, cloak flying, dust behind",
    34: "A confident smiling queen with a gold crown sits on a throne carved with lions, one wooden staff in one hand and one big sunflower in the other, a black cat sitting at her feet",
    35: "A bold king with a gold crown and a big coral cloak leans forward on his throne, one wooden staff in his hand, one small salamander lizard by his foot",
    # cups
    36: "One large hand reaches out of a cloud holding one big golden cup that overflows in five streams into a lily pond below, a white dove flying down to it",
    37: "Two people face each other and touch two golden cups together in a toast, one cup each, a pair of wings and a small lion's face above them, a cottage on a hill",
    38: "Three friends in long dresses and tunics dance in a ring in an orchard, each holds one golden cup up high in one hand, exactly three golden cups touching in the middle above their heads, pumpkins and grapes at their feet",
    39: "A bored young person with folded arms sits cross-legged under a big tree looking down. Three golden cups stand in a row on the grass in front. At the upper right a small cloud floats in the sky, and out of the cloud comes one separate giant hand holding a fourth golden cup",
    40: "A sad figure in a long black cloak with bowed head stands in the middle by a river. On the ground at the left lie three golden cups tipped over with wine spilling out. On the ground at the right stand two golden cups upright and full. A bridge and a small castle beyond",
    41: "Two children in an old garden, one gives the other a golden cup filled with white flowers. In front of them along the bottom of the picture stands a neat row of five golden cups, each filled with white flowers. An old house behind",
    42: "A person seen from behind throws up their arms before a big cloud with seven golden cups floating on it, three cups in the top row and four cups in the bottom row, a little dragon peeping out of one cup, a tiny castle in another, jewels in another",
    43: "Eight golden cups stand in the foreground stacked in two neat rows, four cups in the bottom row and four cups in the top row. Behind them a person in a cloak with a walking stick walks away up a hill under a crescent moon",
    44: "A very pleased round innkeeper with folded arms sits on a bench, behind on one long curved shelf stand nine golden cups in a single row",
    45: "A wide rainbow arches across the sky with ten small golden cups standing in a line along the top of the arch, below it in a cottage garden two parents with arms round each other wave and two children dance",
    46: "A young person in a flowery tunic and a floppy hat stands by the sea holding up one golden cup, a friendly fish pops its head out of the cup and they look at each other",
    47: "A dreamy knight with small wings on his helmet rides a slow white horse beside a river, carefully holding out one full golden cup",
    48: "A gentle queen with a gold crown sits on a throne shaped like a shell at the edge of the sea, looking kindly at one large golden cup with a lid that she holds in both hands, pebbles at her feet",
    49: "A calm king with a gold crown sits on a stone throne that floats on wild stormy waves, one golden cup in his hand, a jumping fish on one side and a small ship on the other",
    # swords
    50: "One large hand reaches out of a cloud gripping one upright shining sword, its point passing through a gold crown with a leafy branch hanging from it, sharp blue mountains below",
    51: "A blindfolded person in a pale robe sits on a stone bench with arms crossed over the chest, holding exactly two long swords, one in each hand, pointing up to the left and the right, calm sea with rocks and a thin crescent moon behind",
    52: "One big coral red heart in the middle of the picture pierced by three long steel swords with pale shining blades and gold cross-shaped handles at the top, one sword straight down and one slanting in from each side, grey rain clouds and slanting rain",
    53: "A knight in armour lies asleep on his back on a stone bed with hands folded. On the wall above hang three swords in a row pointing down. On the front of the stone bed one long sword is carved lying flat. A stained glass window",
    54: "A smug person on a windy shore holds three swords in their arms, all three pointing up. On the sand at their feet lie two swords, one on the left and one on the right, not touching. Far behind, two sad figures walk away towards the water with bowed heads",
    55: "A small wooden boat seen from the side crosses a calm river. In the front half of the boat six swords stand upright side by side in a row. In the back half a ferryman with a long pole stands behind one hooded passenger. Far shore with trees",
    56: "A sly person tiptoes away to the left hugging a bundle of five swords with all five sword handles showing side by side, looking back over the shoulder. At the right edge two more swords stand stuck upright in the grass, side by side. Striped round tents behind",
    57: "A blindfolded person in a long coral dress loosely tied with a ribbon stands on wet sand. Eight tall steel swords with gold handles stand upright in a row behind them like a fence, points down in the sand, evenly spaced from the left edge to the right edge, a castle on a cliff far behind",
    58: "A person in pyjamas sits up in bed at night with their face in their hands, nine long horizontal swords hang one above another on the dark wall behind, a patchwork quilt with roses",
    59: "A person in a coral cloak lies face down on the ground sound asleep, ten tall swords stand upright in a row along behind them like a fence, black sky above and a bright golden sunrise low over calm water",
    60: "An alert young person stands on a windy hill holding one upright sword in both hands and looking sideways, hair and clouds blowing, birds in the sky",
    61: "A knight in armour with the visor down charges at full gallop on a white horse, one long sword raised high, trees bent by the wind, a windmill far behind",
    62: "A wise older queen with a gold crown sits sideways on a high throne carved with butterflies, one upright sword in her right hand, her left hand held out, clouds low behind",
    63: "A serious king with a gold crown and spectacles sits facing us on a tall throne, one upright sword in one hand, a big open book on his knee, two birds in the sky",
    # pentacles
    64: "One large hand reaches out of a cloud holding one big round gold coin with a five-pointed star on it, a garden with lilies and a gate in a hedge below",
    65: "A dancing juggler in a tall red hat on one foot juggles exactly two big round gold coins with stars on them, one in each hand, a looping ribbon joining them in a figure of eight, ships on big waves behind",
    66: "A stonemason stands on a bench carving inside a church, two others beside him hold up a plan, three round gold coins with stars set in the stone arch above them",
    67: "A miser with a crown sits hunched on a block hugging one big round gold coin with a star to the chest, one coin balanced on top of the crown, one coin under each foot, a town behind",
    68: "Two poor people in ragged cloaks walk through falling snow, one on crutches, past a glowing church window with five round gold coins in the design of the glass, night",
    69: "A kind rich merchant in a gold hat stands in the middle holding a small pair of scales in one hand and dropping one small coin with the other into the open hands of two kneeling people, one on each side. In the sky above are six big round gold coins with stars, three on the left and three on the right",
    70: "One single gardener alone leans on a spade and looks at a tall bean plant beside them, seven round gold coins with stars grow on the plant like fruit",
    71: "A craftsman sits at a workbench hammering a star into one round gold coin, seven finished gold coins with stars hang in one vertical line on a post beside him",
    72: "An elegant person in a long flowered robe stands in the middle with a falcon on a gloved hand. On the left a tall leafy vine carries four big round gold coins with stars in one column. On the right a tall leafy vine carries five big round gold coins with stars in one column. A snail on the path",
    73: "A white-haired grandparent in a patterned cloak sits stroking two white dogs, a young couple and a child behind. On either side stands a tall stone pillar, five big round gold coins with stars in one column on the left pillar and five big round gold coins with stars in one column on the right pillar",
    74: "A studious young person in a green field holds up one big round gold coin with a star in both hands and gazes at it, a notebook tucked in the belt, ploughed land behind",
    75: "A patient knight in armour sits on a heavy dark horse standing perfectly still in a ploughed field, holding one round gold coin with a star",
    76: "A warm motherly queen with a gold crown sits on a throne covered in carved fruit in a rose garden, one big round gold coin with a star in her lap, a small rabbit by her feet, a pot of soup steaming nearby",
    77: "A contented round king with a gold crown in robes covered with grapes lounges on a comfy throne carved with bulls' heads, one round gold coin with a star on his knee, castle behind",
    "back": "An ornate symmetrical playing card back pattern, nested diamonds and rays around one central eight-pointed star, small moons and suns in the corners, no people",
}
assert set(range(78)) <= set(SCENES)


def suit(card):
    return "major" if card == "back" or card < 22 else ("wands", "cups", "swords", "pentacles")[(card - 22) // 14]


# A line about what people wear makes the model add people, so these cards do not get it.
NOBODY = {10, 18, 22, 29, 36, 50, 52, 64, "back"}


def words(card, pack="linocut"):
    look, skies, instead = LOOKS[pack]
    sky, scene = skies[suit(card)], BACKS.get(pack, SCENES["back"]) if card == "back" else SCENES[card]
    for a, b in instead.items():
        scene = scene.replace(a, b)
    if card == "back" and pack == "kitchen":
        sky = "the plate and the cloth seen from straight above, no sky"
    folk = "There are no people in the picture. " if card in NOBODY else "Timeless folk clothing. "
    return f"{scene}. {look.format(sky=sky if pack == 'hours' else sky[0].upper() + sky[1:], folk=folk)}"


def paint(card, seed, out, pack):
    path = os.path.join(out, f"{card:02d}-{seed}.png" if card != "back" else f"back-{seed}.png")
    if os.path.exists(path):
        return
    t = time.time()
    r = subprocess.run(["limn", "generate", words(card, pack), "-m", MODEL, "-s", SIZE, "--seed", str(seed), "-o", path], capture_output=True, text=True, timeout=400)
    print(pack, card, seed, f"{time.time() - t:.0f} s", "" if r.returncode == 0 else "FAILED", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cards", nargs="*")
    p.add_argument("--seed", type=int, default=21)
    p.add_argument("--pack", choices=LOOKS, default="linocut")
    p.add_argument("--out")
    a = p.parse_args()
    a.out = a.out or os.path.join(HERE, "art", "raw", "" if a.pack == "linocut" else a.pack)
    os.makedirs(a.out, exist_ok=True)
    for c in a.cards or SCENES:
        for go in range(3):                     # a busy server is asked again
            try:
                paint(c if c == "back" else int(c), a.seed, a.out, a.pack)
                break
            except subprocess.TimeoutExpired:
                print(c, "timed out", flush=True)
