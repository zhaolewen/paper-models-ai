# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Little Iron Tower for children, inspired by the Eiffel Tower. Of 160 g paper. Run: uv run make_little_iron_tower.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "shared"), str(HERE.parent.parent / "for-adults" / "shared")]
from monument import *
from rescue import bear, SKY, YEL, WHITE, RED, BLUE
IRON, VOID, TRIM, GRASS, PATH = "#C98F5A", "#7B4F2E", "#F2C879", "#A9CF87", "#F3E6C4"
H = lambda z: 62-28*z/57
def tourist(s, key, name, x, y, colour):
    """a bear with a beret, that stands on the base"""
    g = unary_union([Polygon(disc(y, 17, 6.4)), Polygon(disc(y-5, 21.6, 2.7)), Polygon(disc(y+5, 21.6, 2.7)), Polygon([(y-7, 0), (y+7, 0), (y+5, 13), (y-5, 13)]), box(y-2, 20, y+2, 26)]); q = [p for p in list(g.exterior.coords)[:-1]]
    k = next(i for i in range(len(q)) if q[i][1] > 25.9 and q[(i+1) % len(q)][1] > 25.9); n = len(q); b = next(i for i in range(n) if q[i][1] < .01 and q[(i+1) % n][1] < .01)
    P = [(x, a, z) for a, z in q]; hint = (-1, 0, 0)
    art = [fl("front", R(y-8, 0, y+8, 12.5), colour)]+bear("front", y, 17, 6.4)+[fl("front", [(y-7, 21.5), (y+7, 21.5), (y+5, 25), (y+2, 25), (y+2, 26), (y-2, 26), (y-2, 25), (y-5, 25)], RED)]
    s.plate(key, name, P, hint, k, "#A9713F", "body", b, art)
def build():
    s = Monument(file="little-iron-tower", title="Little Iron Tower", sub="A tall tower to cut, fold and glue, for children", inspired="Inspired by the Eiffel Tower in Paris. Not made or approved by its owner or operator.", accent="#B9652B", packing=(2.2, 1.5), order=ORDER)
    s.simple(["30 cm high, on a base of 13 x 13 cm."], ["Ask an adult to help with the small parts at the top."], "Scissors, a ruler and glue.")
    s.cover_box("G", "Base", (-67, 67, -67, 67), 0, (-67, 67, -67, 67), -7, "#DCCBA8", [fl("top", R(-70, -70, 70, 70), GRASS), fl("top", R(-70, -15, 70, 15), PATH), fl("top", R(-15, -70, 15, 70), PATH), fl("top", disc(0, 0, 24), PATH)]+[fl("top", disc(a*b, c*b, 2.2, 12), k) for a, c, k in ((-1, .4, RED), (-1, -.42, YEL), (1, .4, YEL), (1, -.42, RED), (.4, 1, WHITE), (-.42, 1, RED), (.4, -1, RED), (-.42, -1, WHITE)) for b in (64,)], corner=6)
    ar = arc(36, 0, 43, 14); face = [(-62, 0)]+ar+[(62, 0), (H(57), 57), (-H(57), 57)]
    def art(v):
        ring = Polygon([(-42, 0)]+arc(42, 0, 49, 20)+[(42, 0)]); a = [k for t in trusses([(-62, 0), (62, 0), (H(57), 57), (-H(57), 57)], 4, 2.6, 8) for k in shapes(v, t.difference(ring.buffer(1)), VOID)]
        return a+[fl(v, list(ring.exterior.coords)[:-1], TRIM)]
    f3 = lambda d: [turn((-H(z), y, z), d) for y, z in face]; hint = lambda d: turn((-1, 0, 0), d)
    for i, n in ((0, "front"), (2, "back")):
        T = []
        for d in (i, i+1):
            p = lambda y, z, d=d: turn((-H(z), y, z), d); T += [(p(-62, 0), p(-36, 0)), (p(36, 0), p(62, 0)), (p(-H(57), 57), p(H(57), 57))]
        ends = [e for d in (i, i+1) for e in [(turn((-62, 62, 0), d), turn((-H(57), H(57), 57), d)), (turn((-62, -62, 0), d), turn((-H(57), -H(57), 57), d))]]
        near = lambda a, b: np.allclose(a, b); free = [e for e in ends if sum(near(e[0], o[0]) for o in ends) == 1]
        s.skin("AB"[i//2], f"Legs, {n}", [(f3(i), hint(i)), (f3(i+1), hint(i+1))], IRON, T+free[:1], around(art), h=6)
    fence = lambda v, h, z0, z1, n: [fl(v, R(a+.9, z0+1.2, b-.9, z1-1.6), VOID) for a, b in spans(-h, h, n)]
    s.cover_box("C", "First floor", (-41, 41, -41, 41), 57.3, (-H(49)-.3, H(49)+.3, -H(49)-.3, H(49)+.3), 49, TRIM, around(lambda v: fence(v, 38, 49, 57.3, 15))+[fl("top", R(-38, -38, 38, 38), PATH)], corner=5)
    s.block("D", "Middle part", (sq(29, 57.5), sq(17, 112)), IRON, "body", lattice(sq(29, 57.5), sq(17, 112), 2, 2.8, VOID, 2)+around(lambda v: [fl(v, disc(0, 84.7, 8.5), SKY)]+bear(v, 0, 83.6, 5.2)), caps="B", flaps="A", h=6)
    s.block("E", "Second floor", (sq(19, 112), sq(23, 119)), TRIM, "body", around(lambda v: fence(v, 19, 112, 119, 8)), h=5.5)
    for k, n, a, b, z0, z1, m in (("K", "Tower, part 1", 13.5, 9, 119, 185, 3), ("L", "Tower, part 2", 9, 6, 185, 258, 5)): s.block(k, n, (sq(a, z0), sq(b, z1)), IRON, "body", lattice(sq(a, z0), sq(b, z1), m, 2.2, VOID), h=5.5)
    s.block("M", "Lookout", (sq(9, 258), sq(9, 268)), TRIM, "body", around(lambda v: [fl(v, R(a+1, 260.5, b-1, 265.5), SKY) for a, b in spans(-8, 8, 3)]), h=5)
    s.block("N", "Pointed roof", (sq(7, 268), sq(1.6, 300)), RED, "body", caps="A", h=5)
    tourist(s, "T1", "Bear with a blue shirt", -55, -7, BLUE); tourist(s, "T2", "Bear with a yellow shirt", -45, 9, YEL)
    for a in (-1, 1):
        for b in (-1, 1): s.spot("G", "", *sorted((a*36, a*62)), *sorted((b*36, b*62)))
    s.spot("C", "D", -29, 29, -29, 29); s.place(("K", "E"), ("N", "M")); return s
ORDER = "G T1 C B L K D A T2 M N E".split()
def words(s):
    I = s.items; ev = list(s.pieces); up = lambda k, z: {k: (0, 0, z)}
    s.cover = [(I(ev), (32, 12), (108, 8, 104, 190)), (I(["G", "A", "B", "C", "T1", "T2"]), (25, 12), (206, 60, 84, 90))]
    s.steps = [
    ("Legs", ["G", "A", "B"], I(["A", "B"], ["G"], {"A": (-16, 0, 0), "B": (16, 0, 0)}), (35, 22), "Fold the edges of the base G down and glue the corners. Fold the legs A and B in the middle, and glue them together at the two corners. Fold the small flaps in and glue the feet on the base, on the outlines."),
    ("First floor and middle", ["C", "D"], I(["C", "D"], ["G", "A", "B"], up("C", 14) | up("D", 28)), (35, 20), "Fold the sides of C down and glue the corners. Glue it on the legs, like a lid. Glue the middle part D, fold its lower flaps in and glue it on the outline."),
    ("Up, up, up!", ["E", "K", "L", "M", "N"], I(["E", "K", "L", "M", "N"], ["D"], {"E": (0, 0, 6), "K": (0, 0, 14), "L": (0, 0, 22), "M": (0, 0, 30), "N": (0, 0, 38)}), (35, 14), "Glue all these parts as closed boxes. Then build them on each other, from big to small. Look from the front and from the side: is your tower straight?"),
    ("Visitors", ["T1", "T2"], I(["T1", "T2"], ["G", "A", "B", "C"], {"T1": (-10, 0, 0), "T2": (-10, 0, 0)}), (20, 14), "Fold the bears double at the top of their hats, glue them and cut them out. Fold the flap back and glue them on the base. They want to go up!")]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
