# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Pip the Robot: head and body turn, arms swing, tummy door opens. The tubes are locked by flaps that fold open at their ends. Of 160 g paper only. Run: uv run make_robot.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent / "for-adults" / "shared"))
from robot import *

TEAL, NAVY, ORANGE, YEL, CREAM, WHITE, RED = "#4FBFB3", "#2E4A62", "#F28C45", "#FFD25E", "#FFF4DC", "#FFFFFF", "#EB5B5B"
NX, AX, AZ, D, H = -4, 8, 86, 8.4, 9.                    # neck, arm axle, thickness of the tubes, holes
heart = lambda y, z, r: [(y+r*16*math.sin(t)**3/16, z+r*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in np.arange(40)*math.pi/20]
K = 1.1                                                  # everything except the tubes is made this much bigger
class Big(Robot):
    q = staticmethod(lambda P: [tuple(float(a)*K for a in p) for p in P])
    def reg(s, key, name, pc, colour, group, art=()): return super().reg(key, name, pc, colour, group, [(v, dict(kw, pts=s.q(kw["pts"]))) for v, kw in art])
    def block(s, key, name, AB, colour, group, art=(), holes=(), **k): return super().block(key, name, [s.q(P) for P in AB], colour, group, art, [(s.q([p])[0], d) for p, d in holes], **k)
    def plate(s, key, name, P, *a, **k): return super().plate(key, name, s.q(P), *a, **k)
    def peg(s, key, name, a, b, *r): return super().peg(key, name, *s.q([a, b]), *r)
    def cap(s, key, name, c, axis, r, *a): return super().cap(key, name, s.q([c])[0], axis, r*K, *a)
    def tube(s, key, name, a, b, length, group, n=5, h=5.5):
        """rolled tube; its last turn has flaps on both ends that fold open like a flower. Pictures: key = open, key0 = straight, key1 = only the first end open"""
        super().peg(key, name, *s.q([a, b]), D, length, group); pc = s.pieces[key]; f = pc.faces[0]; L = f.p3[1][0]; w = math.pi*D/n
        for x, o in ((0, 1), (L, -1)):
            for i in range(n):
                y = length-(i+1)*w; pc.hinge(f, [(x, y, 0), (x, y+w, 0), (x, y+w-.7, h), (x, y+.7, h)], (o, 0, 0), (x, y, 0), (x, y+w, 0))
        pc.finish(); a, b = (V(*p) for p in s.q([a, b])); ax = unit(b-a); u = unit(np.cross(ax, V(1, .3, .2))); v = np.cross(ax, u); wall = s.show[key]
        for k, ends in ((key, (1, 1)), (key+"0", (0, 0)), (key+"1", (1, 0))):
            q = Piece("", "x"); q.faces = list(wall.faces); s.show[k] = q; s.group[k] = group
            for c, d, opened in ((a, -ax, ends[0]), (b, ax, ends[1])):
                for i in range(n):
                    e = lambda t, m: c+(u*math.cos(t)+v*math.sin(t))*(D/2+(m if opened else 0))+d*(0 if opened else m); t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n
                    q.add([e(t0, 0), e(t1, 0), e(t1-.12, h), e(t0+.12, h)]).fill = "#E9CD95"
UP = lambda art, dz: [(v, dict(k, pts=[(a, b+dz) for a, b in k["pts"]])) if v != "top" else (v, k) for v, k in art]
def build():
    s = Big(file="moving-robot", title="Pip the Robot", sub="A paper robot that can move, for children", accent="#22857A", packing=(3., 1.5), order=ORDER)
    s.joints = dict(neck=("z", NX, 0), waist=("z", NX, 0), armR=("y", AX, AZ), armL=("y", AX, AZ), door=("z", -21.2, 16)); s.joints = {k: (a, x*K, z*K) for k, (a, x, z) in s.joints.items()}; s.chains = dict(legs=[], body=["waist"], head=["neck"], armR=["armR", "waist"], armL=["armL", "waist"], door=["door", "waist"])
    s.block("A", "Body", (boxsec(-21, 21, -27, 27, 42), boxsec(-21, 21, -27, 27, 98)), TEAL, "body",
        [fl("front", R(-16, 48, 16, 80), CREAM), fl("front", heart(0, 64, 12), RED), fl("back", R(-14, 56, 14, 84), NAVY)]+[fl("back", disc(y, z, 3), c) for (y, z), c in zip([(-7, 76), (7, 76), (-7, 64), (7, 64)], (YEL, RED, ORANGE, TEAL))]+[fl(v, R(-40, 41, 40, 45), NAVY) for v in ("front", "back", "side")]+[ln("front", (16.5, 47.5), (16.5, 80.5), w=.4, c="#000000")]+[fl("front", disc(y, 89, 2.4), c) for y, c in ((-10, YEL), (0, ORANGE), (10, RED))],
        [((NX, 0, 42), H), ((NX, 0, 98), H), ((AX, 27, AZ), H), ((AX, -27, AZ), H)], h=7)
    s.block("L", "Hips", (boxsec(-16, 18, -25, 25, 34.4), boxsec(-16, 18, -25, 25, 41.6)), NAVY, "legs", [], [((NX, 0, 34.4), H), ((NX, 0, 41.6), H)], h=6)
    s.block("B", "Head", (boxsec(-22, 20, -27.2, 27.2, 99), boxsec(-22, 20, -27.2, 27.2, 141)), YEL, "head",
        UP([fl("front", R(-23, 107, 23, 138), NAVY)]+mir("front", disc(11, 126, 6.5), WHITE)+mir("front", disc(10, 125.5, 3.2), NAVY)+[fl("front", [(-9, 116), (9, 116), (6, 111.5), (0, 110), (-6, 111.5)], RED)]+mir("front", disc(18.5, 115, 2.4), ORANGE)+[ln("top", (0, -5), (0, 5), w=.4, c="#000000")]
        + [("side", dict(pts=disc(-1, 122, 9), fill=ORANGE)), ("side", dict(pts=disc(-1, 122, 5), fill=CREAM))]+[ln("back", (-27.2, z), (27.2, z)) for z in (115, 122, 129)], -2), [((NX, 0, 99), H)], h=7)
    q = s.show["B0"] = Piece("", "x"); q.faces = [f for f in s.pieces["B"].faces if f.n[2] < .9]; s.group["B0"] = "head"   # picture of the open head
    s.plate("C", "Antenna", [(0, y, z-2) for y, z in ((-5, 143.2), (5, 143.2), (2, 147), (2, 151), (7, 156), (7, 162), (0, 168), (-7, 162), (-7, 156), (-2, 151), (-2, 147))], (-1, 0, 0), 5, ORANGE, "head", 0, [fl("front", heart(0, 157.5, 5), RED)])
    for g, L in ((1, "R"), (-1, "L")):
        w = "right" if g > 0 else "left"; y = sorted((g*27.8, g*43)); lg = sorted((g*4, g*24))
        s.block("D"+L, f"Arm, {w}", (boxsec(0.4, 15.6, *y, 48), boxsec(0.4, 15.6, *y, 95)), ORANGE, "arm"+L, [fl(v, R(-60, 47, 60, 59), NAVY) for v in ("front", "back", "side")]+[fl(v, R(-60, 59, 60, 62), CREAM) for v in ("front", "back", "side")], [((AX, y[0], AZ), H), ((AX, y[1], AZ), H)], h=6)
        s.cap("E"+L, f"Cap, {w}", (AX, g*45.5, AZ), (0, g, 0), 10, YEL, "body", 0, [("side", dict(pts=disc(AX, AZ, 5.5), fill=RED))])
        s.block("F"+L, f"Leg, {w}", (boxsec(-10, 12, *lg, 14.2), boxsec(-10, 12, *lg, 34.2)), YEL, "legs", [ln(v, (-60, z), (60, z)) for v in ("front", "back", "side") for z in (21, 27.5)], h=6)
        s.block("G"+L, f"Foot, {w}", side([(-26, 0), (16, 0), (16, 14), (-14, 14), (-26, 9)], *sorted((g*2, g*26))), NAVY, "legs", [fl("front", R(-60, 3, 60, 6), ORANGE)], h=6)
    s.cap("H", "Neck ring", (NX, 0, 98.5), (0, 0, 1), 11, NAVY, "legs", H)
    s.cap("M", "Head cap", (NX, 0, 100.8), (0, 0, 1), 10, YEL, "legs")
    s.plate("I", "Tummy door", [(-21.3, 16.5, 47.5), (-21.3, 16.5, 80.5), (-21.3, -16.5, 80.5), (-21.3, -16.5, 47.5)], (-1, 0, 0), 2, ORANGE, "door", 0, [("front", dict(pts=R(-12, 52, 12, 76), fill=YEL)), fl("front", disc(-12.8, 64, 2), NAVY)])
    s.tube("J", "Spine", (NX, 0, 34.2), (NX, 0, 100.4), 90, "legs"); s.tube("K", "Arm tube", (AX, -45.2, AZ), (AX, 45.2, AZ), 90, "body")
    s.place(*[(k+L, p) for L in "RL" for k, p in (("F", "L"), ("F", "G"+L))]); return s
ORDER = "EL ER A FL L K DL C I J GL H M GR FR B DR".split()
def words(s):
    I = s.items; ev = list(s.pieces); arms = ["DR", "DL", "ER", "EL"]; legs = ["FR", "FL", "GR", "GL"]
    s.cover = [(I(ev, pose=dict(armR=140, armL=25, waist=-14, neck=22, door=-75)), (35, 14), (108, 24, 98, 166)), (I(ev), (145, 14), (212, 34, 76, 120))]
    s.intro = lambda n, p, colour: [("Size", ["18 cm tall and 10 cm wide."]), ("What moves", ["The head turns, the body turns on the legs, the arms swing and the tummy door opens. What is behind it?"]), ("You need", [f"{p} pages of parts. Print every page once.", "Paper: A4 printing paper, 160 g, for all pages.", "Scissors, glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, and check the 5 cm line on each page."]+([] if colour else ["Colour the parts first, before you cut them out."])+["Ask an adult to cut the round holes with a craft knife, while the paper is still flat, and to snip between the small flaps of the tubes.", "Grey flaps get glue. A thin black outline shows where a part goes."])]
    s.names = []
    s.steps = [
    ("Fold the boxes", ["A", "B", "L", "DR", "DL"]+legs, I(["A", "B0", "L", "DR", "DL"]+legs, move={"B0": (0, 0, 16), "DR": (0, 16, 0), "DL": (0, -16, 0), "L": (0, 0, -9), "GR": (0, 0, -30), "GL": (0, 0, -30), "FR": (0, 0, -20), "FL": (0, 0, -20)}), (35, 24), "Cut out the parts and fold back along the dashed lines. Glue the body, hips, arms, legs and feet. Hold each flap and count to twenty. Glue the head too, but leave its top open!"),
    ("Roll the two tubes", ["J", "K"], I(["J0", "K0"], move={"J0": (0, 0, 0), "K0": (0, 0, -20)}), (35, 14), "Roll each tube round a pencil, the way the arrows point, with the printed side out. The small flaps come last, on the outside. Glue the last turn and take out the pencil. Keep the flaps straight for now. The tubes must slide easily through the round holes."),
    ("Spine and hips", ["J", "L"], I(["L", "J1"]), (35, -28), "Look from below: push the spine through both holes of the hips. Fold its bottom flaps open like a flower and glue them flat under the hips. Let it dry. The flaps at the top stay straight."),
    ("Legs and feet", legs, I(legs, ["L", "J1"], {k: (0, 0, -8 if k[0] == "F" else -16) for k in legs}), (35, -14), "Glue the legs under the hips, on the outlines. They sit on top of the open flaps and lock the spine. Then glue the feet under the legs. This part is all glued: only the body above it will turn."),
    ("Body and arm tube", ["A", "K"], I(["A", "K0"], ["L", "J1"]+legs, {"A": (0, 0, 14), "K0": (0, 45, 14)}), (35, 14), "Slide the body over the spine. No glue: it must turn on the hips! Push the arm tube through the two holes in the sides, also without glue. Its flaps are still straight."),
    ("Arms", arms, I(arms+["K"], ["A", "L", "J1"]+legs, {"DR": (0, 5, 0), "ER": (0, 24, 0), "DL": (0, -5, 0), "EL": (0, -24, 0), "K": (0, 5, 0)}), (35, 14), "Slide an arm on each end of the tube, without glue. Fold the flaps open, away from the tube. Put glue on the outside of the flaps only, and press a cap on them. Keep a small gap, so that the arm can swing."),
    ("Head", ["B", "H", "M"], I(["H", "B0", "M", "J"], ["A", "L", "K"]+arms+legs, {"M": (0, 0, 62), "B0": (0, 0, 0)}), (35, 48), "Slide the ring and then the open head over the spine, without glue. Reach into the head from above, fold the flaps open and glue the head cap on top of them. Now the head can turn, but it can't fall off."),
    ("Close the head, add the door", ["B", "C", "I"], I(["B", "C", "I"], ["A", "L", "K", "H"]+arms+legs, {"C": (0, 0, 10)}, dict(door=-60)), (35, 14), "Glue the top of the head shut and glue the antenna on the line. Fold the door double. Glue only its flap on the body, along the line next to the heart. Now Pip can wave, look around and turn!"),
    ]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
