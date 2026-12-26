# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Zip the Helicopter: both rotors spin. Of 160 g paper only. Run: uv run make_helicopter.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent / "for-adults" / "shared"))
from robot import *

RED, BLUE, SKY, YEL, WHITE, BROWN, DARK = "#E8574A", "#3F7FBF", "#BFE4F2", "#FFD25E", "#FFFFFF", "#A9713F", "#33414E"
D, H = 8.4, 9.; TX, TZ = 118, 72                          # tubes, holes, axle of the tail rotor
def build():
    s = Robot(file="little-helicopter", title="Zip the Helicopter", sub="A paper helicopter with spinning rotors, for children", accent="#C2402F", packing=(3., 1.5), order=ORDER)
    s.joints = dict(rot=("z", 0, 0), tail=("y", TX, TZ)); s.chains = dict(body=[], rot=["rot"], tail=["tail"]); B = s.block
    win = [(-40, 45), (-31.5, 60), (-22, 66), (-8, 66), (-8, 45)]
    B("A", "Body", side([(-38, 18), (-47, 30), (-47, 44), (-34, 66), (-14, 74), (34, 74), (44, 62), (44, 32), (32, 18)], -23, 23), RED, "body",
        [fl(v, R(-60, 24, 60, 30), YEL) for v in ("front", "back", "side")]+[("side", dict(pts=win, fill=SKY)), ("side", dict(pts=R(0, 36, 24, 66), fill=SKY)), ("side", dict(pts=R(0, 18, 24, 66), w=.4)), ("side", dict(pts=disc(20, 33, 1.3, 14), fill=DARK))]
        +[fl("front", R(-19, 46, 19, 65), SKY), fl("front", disc(-7, 60, 3), BROWN), fl("front", disc(7, 60, 3), BROWN), fl("front", disc(0, 54, 8.5), BROWN)]+mir("front", disc(3.2, 55.5, 1.2, 14), DARK)+[fl("front", disc(0, 51.6, 2.6), "#F3DDBE"), fl("front", disc(0, 52.4, 1, 12), DARK)]
        +mir("front", disc(13, 37, 4), YEL), h=6)
    B("B", "Tail", ([(44.2, y, z) for y, z in ((-9, 42), (9, 42), (9, 61), (-9, 61))], [(105, y, z) for y, z in ((-6, 48), (6, 48), (6, 61), (-6, 61))]), RED, "body", [("side", dict(pts=R(62, 40, 72, 64), fill=YEL)), ("side", dict(pts=R(82, 40, 92, 64), fill=YEL))], h=5.5)
    B("C", "Tail fin", side([(105.2, 48), (120, 48), (132, 84), (112, 84), (105.2, 64)], -5, 5), BLUE, "body", [("side", dict(pts=R(90, 78, 140, 81), fill=YEL))], [((TX, y, TZ), H) for y in (-5, 5)], h=5)
    B("E", "Engine box", (boxsec(-20, 26, -13, 13, 74.2), boxsec(-16, 20, -13, 13, 86)), BLUE, "body", [ln("side", (x, 77), (x, 83), w=.5) for x in (-8, -3, 2, 7, 12)], [((0, 0, 74.2), H), ((0, 0, 86), H)], h=5.5)
    for i, x in ((1, -24), (2, 20)): B(f"F{i}", "Leg, front" if i == 1 else "Leg, back", (boxsec(x-5, x+5, -30, 30, 9), boxsec(x-5, x+5, -22, 22, 17.8)), DARK, "body", h=5)
    for g, L in ((1, "R"), (-1, "L")): B("G"+L, "Skid, "+("right" if g > 0 else "left"), side([(-46, 8.8), (-54, 14), (-50, 4), (-44, 0), (38, 0), (38, 8.8)], *sorted((g*21, g*30))), BLUE, "body", h=5)
    s.cap("H", "Ring", (0, 0, 86.3), (0, 0, 1), 11, YEL, "body", H)
    bar = lambda f, L, w: [f(-L, -w), f(L, -w), f(L, w), f(-L, w)]
    s.plate("I1", "Rotor blade 1", bar(lambda a, b: (a, b, 86.7), 95, 9), (0, 0, 1), 0, YEL, "rot", None, [fl("top", R(-95, -20, -82, 20), RED), fl("top", R(82, -20, 95, 20), RED)], [((0, 0, 86.7), H)])
    s.plate("I2", "Rotor blade 2", bar(lambda a, b: (b, a, 87.2), 95, 9), (0, 0, 1), 0, YEL, "rot", None, [fl("top", R(-20, -95, 20, -82), RED), fl("top", R(-20, 82, 20, 95), RED)], [((0, 0, 87.2), H)])
    s.cap("K1", "Rotor cap", (0, 0, 90.4), (0, 0, 1), 11, RED, "body")
    s.plate("J1", "Tail blade 1", bar(lambda a, b: (TX+a, -6.2, TZ+b), 25, 7.5), (0, -1, 0), 0, YEL, "tail", None, [], [((TX, -6.2, TZ), H)])
    s.plate("J2", "Tail blade 2", bar(lambda a, b: (TX+b, -6.7, TZ+a), 25, 7.5), (0, -1, 0), 0, YEL, "tail", None, [], [((TX, -6.7, TZ), H)])
    s.cap("K2", "Tail cap, left", (TX, -9.4, TZ), (0, -1, 0), 10.5, RED, "body"); s.cap("K3", "Tail cap, right", (TX, 5.6, TZ), (0, 1, 0), 10.5, RED, "body")
    s.tube("X1", "Mast", (0, 0, 74), (0, 0, 90), D, 90, "body", h=5.5); s.tube("X2", "Tail tube", (TX, 5.3, TZ), (TX, -9, TZ), D, 90, "body", h=5.5)
    s.place(("B", "A"), ("C", "B"), ("E", "A"), ("F1", "A"), ("F2", "A"), *[(f, g) for f in ("GR", "GL") for g in ("F1", "F2")]); return s
ORDER = "K1 A H I2 E F1 I1 C J1 GR J2 X1 B X2 K3 GL K2 F2".split()
def words(s):
    I = s.items; ev = list(s.pieces); legs = ["F1", "F2", "GR", "GL"]; hull = ["A", "B", "C"]
    s.cover = [(I(ev, pose=dict(rot=28, tail=30)), (35, 18), (108, 74, 108, 112)), (I(ev, pose=dict(rot=50, tail=10)), (145, 16), (190, 16, 98, 74))]
    s.intro = lambda n, p, colour: [("Size", ["20 cm long, with a rotor of 19 cm."]), ("What moves", ["The big rotor and the tail rotor spin. Blow on them or give them a push!"]), ("You need", [f"{p} pages of parts. Print every page once.", "Paper: A4 printing paper, 160 g, for all pages.", "Scissors, glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, and check the 5 cm line on each page."]+([] if colour else ["Colour the parts first, before you cut them out."])+["Ask an adult to cut the round holes with a craft knife, while the paper is still flat, and to snip between the small flaps of the tubes.", "Grey flaps get glue. A thin black outline shows where a part goes."])]
    s.names = []
    s.steps = [
    ("Body, tail and legs", hull+legs, I(hull+legs, move={"B": (14, 0, 0), "C": (28, 0, 0), "F1": (0, 0, -10), "F2": (0, 0, -10), "GR": (0, 0, -20), "GL": (0, 0, -20)}), (35, 14), "Fold back along the dashed lines and glue the boxes. Hold each flap and count to twenty. Glue tail B behind the body and fin C behind the tail. Glue the legs F under the body and the skids G under the legs, on the outlines."),
    ("Tubes and engine box", ["X1", "X2", "E"], I(["E", "X11"]), (35, -26), "Roll both tubes round a pencil, the way the arrows point, with the printed side out. Glue the last turn. Look from below: push the mast X1 up through the engine box. Fold the bottom flaps open like a flower and glue them flat under the box."),
    ("Big rotor", ["H", "I1", "I2", "K1"], I(["E", "X1", "H", "I1", "I2", "K1"], hull+legs, {"H": (0, 0, 5), "I1": (0, 0, 12), "I2": (0, 0, 18), "K1": (0, 0, 32)}), (35, 24), "Glue the engine box on the roof: now the mast is locked. Fold the blades double. Glue them together as a cross, hole on hole. Slide the ring and the rotor on the mast, without glue. Fold the top flaps open and glue the cap on them. Keep a small gap!"),
    ("Tail rotor", ["J1", "J2", "K2", "K3"], I(["C", "X2", "J1", "J2", "K2", "K3"], ["B"], {"J1": (0, -10, 0), "J2": (0, -15, 0), "K2": (0, -26, 0), "K3": (0, 14, 0)}), (-35, 16), "Push the tail tube through the fin. Fold the flaps on the right side open, glue them on the fin and glue cap K3 on top. Glue the tail blades as a cross and slide them on the other end, without glue. Fold the flaps open and glue on cap K2. Ready to fly!"),
    ]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
