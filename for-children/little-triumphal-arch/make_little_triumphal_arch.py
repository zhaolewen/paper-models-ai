# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Little Triumphal Arch for children, inspired by the Arc de Triomphe. Of 160 g paper. Run: uv run make_little_triumphal_arch.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "shared"), str(HERE.parent.parent / "for-adults" / "shared")]
from monument import *
from rescue import bear, SKY, YEL, WHITE, RED, BLUE
STONE, LIGHT, SHADE, DEEP, JOINT, GRASS, ROAD = "#F0DFBE", "#FBF3DF", "#DCC296", "#A98652", "#D2BB90", "#A9CF87", "#C9CCD0"
W, D, H = 55, 28, 90; BIG, SMALL = (19, 50, 19), (10, 34, 10)
star5 = lambda x, z, r: [(x+(r if i % 2 == 0 else r*.42)*math.sin(math.pi*i/5), z+(r if i % 2 == 0 else r*.42)*math.cos(math.pi*i/5)) for i in range(10)]
def build():
    s = Gate(file="little-triumphal-arch", title="Little Triumphal Arch", sub="A big stone gate to cut, fold and glue, for children", inspired="Inspired by the Arc de Triomphe in Paris. Not made or approved by its owner or operator.", accent="#A6762E", packing=(3., 2.), order=ORDER)
    s.simple(["12 cm high, on a base of 15 x 9 cm."], ["Ask an adult to help with the arch in the walls."], "Scissors, a ruler and glue.")
    fr = []; sd = []; va = []; a, za, ha = BIG
    for v in ("front", "back"):
        fr += stones(v, W, 0, H, 9, 20, JOINT)+[fl(v, R(-W, 0, W, 6), SHADE), fl(v, R(-W, za-3, W, za), SHADE)]+shapes(v, ring(*BIG, 5), LIGHT)+[fl(v, star5(0, 78.6, 4.4), YEL)]
        for g in (-1, 1): fr += [fl(v, R(min(g*24, g*50), 11, max(g*24, g*50), 42), LIGHT), fl(v, R(min(g*26, g*48), 13, max(g*26, g*48), 40), SKY)]+bear(v, g*37, 27, 8)+[fl(v, [(g*37-9, 32.4), (g*37+9, 32.4), (g*37+6.5, 37), (g*37-6.5, 37)], RED), fl(v, star5(g*42, 71, 7), YEL)]
    for v in ("left", "right"):
        sd += stones(v, D, 0, H, 9, 20, JOINT)+[fl(v, R(-D, 0, D, 6), SHADE), fl(v, R(-D, za-3, D, za), SHADE)]+[fl(v, [(-15, 0), (-15, 34)]+arc(15, 34, 15, 16)+[(15, 34), (15, 0)], LIGHT), fl(v, [(-10, 0)]+arc(10, 34, 10, 16)+[(10, 0)], "#6B5535"), fl(v, star5(0, 71, 7), YEL)]
        va += stones(v, D, 0, za, 9, 20, JOINT)
    s.gate(W, D, H, BIG, SMALL, STONE, LIGHT, fr, sd, va, side=False, n=7, h=6)
    ground = [fl("top", R(-60, -90, 60, 90), GRASS), fl("top", disc(0, 0, 62, 48), ROAD), fl("top", R(-60, -19, 60, 19), LIGHT)]+[fl("top", R(-D, min(g*a, g*W), D, max(g*a, g*W)), SHADE) for g in (-1, 1)]
    s.cover_box("G", "Base", (-45, 45, -74, 74), 0, (-45, 45, -74, 74), -7, SHADE, ground, corner=5)
    s.cover_box("K", "Cornice", (-32.5, 32.5, -59.5, 59.5), 90.3, (-28.4, 28.4, -55.4, 55.4), 83.5, YEL, [], corner=4.5)
    at = [c for v, w, n in (("front", 53, 7), ("back", 53, 7), ("left", 26, 3), ("right", 26, 3)) for i, (p, q) in enumerate(spans(-w+1, w-1, n)) for c in (fl(v, disc((p+q)/2, 102, 5.6), LIGHT), fl(v, disc((p+q)/2, 102, 3.8), (RED, BLUE, YEL)[(i+(n == 3)) % 3]))]
    s.cover_box("T", "Top", (-26, 26, -53, 53), 114, (-26, 26, -53, 53), 90.3, STONE, at+[fl("top", R(-22, -49, 22, 49), SHADE)], flaps=6)
    z = za+ha*math.sin(math.pi*3/7)                 # the flat stone at the top of the arch
    s.plate("F", "Flag", [(-.2, y, z-d) for y, d in ((-3.9, .2), (3.9, .2), (3.9, 4), (9.5, 5), (9.5, 32), (-9.5, 32), (-9.5, 5), (-3.9, 4))], (-1, 0, 0), 4, WHITE, "body", 0, [fl("front", R(-10, z-14, 10, z), BLUE), fl("front", R(-10, z-33, 10, z-23), RED)])
    s.spot("K", "T", -26, 26, -53, 53); return s
ORDER = "T F M B A K G".split()
def words(s):
    I = s.items; ev = list(s.pieces); w = ["M", "A", "B"]
    s.cover = [(I(ev), (32, 18), (108, 68, 180, 124)), (I(ev), (0, 6), (118, 6, 80, 56)), (I(ev), (62, 34), (204, 6, 84, 56))]
    s.steps = [
    ("Passage and flag", ["M", "F"], I(["M", "F"], [], {"F": (-30, 0, 0)}), (32, 14), "Fold the passage M into an arch, with the stones inside. Fold its flaps away from the print. Fold the flag F double, glue it and fold its flap over. Glue the flap to the top of the arch, in the middle."),
    ("Walls", ["A", "B"], I(["A", "B"], ["M"], {"A": (-24, 0, 0), "B": (24, 0, 0)}), (32, 18), "Fold the walls A and B at the corner. Glue A on the front flaps of the passage. Start at the feet and end at the top of the arch. Then glue B at the back, and close the two corners."),
    ("Base", ["G"], I(w, ["G"], {k: (0, 0, 22) for k in w}), (32, 24), "Fold the edges of the base G down and glue the corners. Fold the bottom flaps of the walls inside and glue the arch on the two dark places."),
    ("Roof", ["K", "T"], I(["K", "T"], w+["G"], {"K": (0, 0, 14), "T": (0, 0, 32)}), (32, 22), "Fold the top flaps of the walls in. Fold the sides of the yellow part K down, glue the corners and put it on the walls like a lid. Make the top T, fold its lower flaps in and glue it on the outline. Hooray!")]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
