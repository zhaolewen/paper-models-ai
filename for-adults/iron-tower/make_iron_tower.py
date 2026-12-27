# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Great Iron Tower, 1:800, inspired by the Eiffel Tower. Of 160 g paper. Run: uv run make_iron_tower.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from monument import *
IRON, VOID, TRIM, STONE, GRASS, PATH, GLASS = "#A67C52", "#5B4029", "#C9A273", "#D8CDB9", "#9DBB7C", "#E9DFC8", "#BFDDE6"
G, R1, R2, R3 = 78, 72, 144, 345                                # half of the base, heights of the three floors
half = lambda z: G-(G-44.5)*(z-7)/(R1-7); wide = lambda z: 31-13*(z-7)/(R1-7)
CORNERS = [(-1, -1), (-1, 1), (1, 1), (1, -1)]

def corner(o, w, z, c):
    x, y = (sorted((k*o, k*(o-w))) for k in c); return boxsec(*x, *y, z)
def gallery(v, h, z0, z1, n):
    """a row of small arches with a hand rail above"""
    out = [ln(v, (-h-9, z1-1.1), (h+9, z1-1.1), w=.3, c=VOID)]
    for a, b in spans(-h, h, n): m, r = (a+b)/2, (b-a)*.34; out.append(fl(v, [(m-r, z0+1.2)]+[(m+x, z) for x, z in arc(r, z1-2.4-r, r, 8)]+[(m+r, z0+1.2)], VOID))
    return out
def arch_shape():
    a = half(24)-wide(24)-1; e = half(24)-wide(24)+7; t = half(71.6)-wide(71.6)+7
    return a, [(-t, 71.6), (-e, 24)]+arc(a, 24, 37, 24)+[(e, 24), (t, 71.6)]
def build():
    s = Monument(file="iron-tower", title="Great Iron Tower", sub="1:800 paper model of an iron lattice tower, for adults", inspired="Inspired by the Eiffel Tower in Paris. Not made or approved by its owner or operator.", accent="#8A5F38", packing=(1.8, 2.), order=ORDER)
    s.simple(["41 cm high, on a base of 17 x 17 cm."], ["The four legs of one floor are all the same, so you can't mix them up."], "Scissors, a craft knife, a ruler, glue and 1 toothpick.")
    ground = [fl("top", R(-83, -83, 83, 83), GRASS), fl("top", R(-83, -20, 83, 20), PATH), fl("top", R(-20, -83, 20, 83), PATH), fl("top", disc(0, 0, 32), PATH), fl("top", disc(0, 0, 13), GLASS)]
    s.cover_box("G", "Base", (-83, 83, -83, 83), 0, (-83, 83, -83, 83), -8, STONE, ground, corner=6)
    for i, y in enumerate((-45, 45), 1): s.block(f"B{i}", f"Beam {i}, under the base", ([(-75, y+u, z) for u, z in ((-3.8, -8), (3.8, -8), (3.8, -.4), (-3.8, -.4))], [(75, y+u, z) for u, z in ((-3.8, -8), (3.8, -8), (3.8, -.4), (-3.8, -.4))]), "#FFFFFF", "body", caps="", h=5)
    for i, c in enumerate(CORNERS, 1):
        s.block(f"F{i}", f"Foot {i}", (corner(80, 35, 0, c), corner(79, 33, 7, c)), STONE, "body", around(lambda v: [ln(v, (-90, z), (90, z)) for z in (2.4, 4.8)]), h=4.5)
        A, B = corner(half(7), wide(7), 7, c), corner(half(R1), wide(R1), R1, c); s.block(f"L{i}", f"Lower leg {i}", (A, B), IRON, "body", lattice(A, B, 4, 2.4, VOID), h=5)
        A, B = corner(41, 17, 80, c), corner(24.5, 12, R2, c); s.block(f"M{i}", f"Middle leg {i}", (A, B), IRON, "body", lattice(A, B, 5, 1.9, VOID), h=4.5)
        a, q = arch_shape(); d = i-1; hint = turn((-1, 0, 0), d); shape = Polygon(q); v = ("front", "left", "back", "right")[d]; sgn = 1 if d in (0, 1) else -1
        ring = Polygon(q).intersection(Polygon([(-a-9, 24)]+[(x*(a+5)/a, 24+(z-24)*42/37) for x, z in arc(a, 24, 37, 24)]+[(a+9, 24)])); cells = [box(x, 20, y-1.5, 80).intersection(shape.buffer(-2)).difference(ring.buffer(1)) for x, y in spans(-52, 53.5, 19)]
        art = [k for c_ in cells for k in shapes(v, c_, VOID)]+shapes(v, ring, TRIM)
        s.plate(f"A{i}", f"Arch {i}", [turn((-half(z)-.4, y, z), d) for y, z in q], hint, len(q)-1, IRON, "body", None, art)
    s.sheet("P", "First floor, from below", sq(45.5, R1), (0, 0, -1), IRON, [k for t in trusses([(-44, -44), (44, -44), (44, 44), (-44, 44)], 4, 2, 4) for k in shapes("bot", t, VOID)]+[fl("bot", [(a*x, b*y) for x, y in R(26.5, 26.5, 44.5, 44.5)], TRIM) for a in (-1, 1) for b in (-1, 1)])
    s.cover_box("Q", "First floor", (-50, 50, -50, 50), 80, (-45.5, 45.5, -45.5, 45.5), R1, IRON, around(lambda v: gallery(v, 46, 72, 80, 22))+[fl("top", R(-48, -48, 48, 48), TRIM), fl("top", R(-15, -15, 15, 15), VOID)], flaps=5)
    for i in range(4):
        o = lambda z, i=i: [turn(p, i) for p in boxsec(-42, -30, -20, 20, z)]
        s.block(f"H{i+1}", f"Pavilion {i+1}", (o(80), o(88)), "#8D3B2E", "body", around(lambda v: [fl(v, R(a+.8, 82, b-.8, 86.4), GLASS) for a, b in spans(-42, 42, 14)]), h=4)
    s.block("S", "Second floor", (sq(26, R2), sq(31, 151)), IRON, "body", around(lambda v: gallery(v, 27, 144, 151, 14))+[fl("top", R(-29.5, -29.5, 29.5, 29.5), TRIM)], h=5)
    s.block("T", "Upper deck", (sq(21, 151), sq(21, 156)), TRIM, "body", around(lambda v: [fl(v, R(a+.6, 152.2, b-.6, 154.8), GLASS) for a, b in spans(-20, 20, 10)]), h=4)
    for i, (h0, h1, z0, z1, n, g) in enumerate(((16, 11, 156, 210, 3, 2.2), (11, 7.5, 210, 270, 5, 1.8), (7.5, 5, 270, R3, 8, 1.5)), 1):
        s.block(f"U{i}", f"Spire, part {i}", (sq(h0, z0), sq(h1, z1)), IRON, "body", lattice(sq(h0, z0), sq(h1, z1), n, g, VOID), h=4.5)
    s.block("V", "Third floor", (sq(6, R3), sq(9, 350)), IRON, "body", around(lambda v: gallery(v, 7, 345, 350, 6)), h=4)
    s.block("W", "Cabin", (sq(6, 350), sq(6, 359)), TRIM, "body", around(lambda v: [fl(v, R(a+.5, 353, b-.5, 357), GLASS) for a, b in spans(-5.5, 5.5, 3)]), [((0, 0, 359), 3.)], h=4)
    s.block("X", "Roof", (sq(6, 359), sq(1.7, 367)), IRON, "body", [], [((0, 0, 359), 3.)], caps="A", h=3.6)
    s.peg("Y", "Antenna", (0, 0, 350.6), (0, 0, 412), 2.8, 40, "body", IRON)
    N = "1234"; s.place(*[(f"F{i}", "G") for i in N], *[(f"L{i}", f"F{i}") for i in N], *[(f"L{i}", "P") for i in N], *[(f"M{i}", "Q") for i in N], *[(f"H{i}", "Q") for i in N], *[(f"M{i}", "S") for i in N], ("T", "S"), ("U1", "T"), ("W", "V")); return s
ORDER = "A1 A3 L2 H1 L4 B1 H2 B2 H4 S A2 V W G U3 U1 H3 M1 U2 M3 L3 M2 F4 A4 Q T X F1 L1 F2 P F3 M4 Y".split()
def words(s):
    I = s.items; ev = list(s.pieces); q = lambda k: [k+i for i in "1234"]; up = lambda ks, z: {k: (0, 0, z) for k in ks}
    s.cover = [(I(ev), (32, 12), (108, 8, 100, 190)), (I(ev), (45, -14), (205, 40, 84, 130))]
    low = ["G", "B1", "B2"]+q("F"); one = low+q("L")+q("A")+["P"]; two = one+["Q"]+q("H")+q("M")
    s.steps = [
    ("Base", low, I(["G"]+q("F"), ["B1", "B2"], up(q("F"), 14)), (35, 24), "Fold the edges of the base G down and glue the corners. Glue the beams B1 and B2 into square tubes, and glue them under the base. Glue the four feet F and set them on their outlines."),
    ("Lower legs", q("L")+["P"], I(q("L")+["P"], low, {"P": (0, 0, 22)}), (35, 16), "Glue the four lower legs L as closed boxes. Glue them on the plate P first, with the plate upside down on the table: the legs lean outwards. When the glue is dry, turn it over and glue the legs on the feet."),
    ("Arches", q("A"), I(q("A"), low+q("L")+["P"], {k: tuple(18*a for a in turn((-1, 0, 0), i)) for i, k in enumerate(q("A"))}), (30, 10), "Fold each arch A double at the top edge, glue the layers together and then cut out the shape. Glue one on each side, over the edges of two legs, right under the floor."),
    ("First floor", ["Q"]+q("H"), I(["Q"]+q("H"), one, up(["Q"], 16)|up(q("H"), 32)), (35, 24), "Fold the sides of the floor Q down, glue the corners and fold the lower flaps in. Glue it on the plate P. Glue the four pavilions H and set them on their outlines."),
    ("Middle legs", q("M")+["S"], I(q("M")+["S"], one+["Q"]+q("H"), up(["S"], 18)), (35, 16), "Glue the four middle legs M and the second floor S as closed boxes. Glue the legs under the floor first, upside down on the table. Then glue them on the first floor."),
    ("Spire", ["T", "U1", "U2", "U3"], I(["T", "U1", "U2", "U3"], ["S"], {"T": (0, 0, 8), "U1": (0, 0, 18), "U2": (0, 0, 28), "U3": (0, 0, 38)}), (35, 14), "Glue the deck T and the three parts of the spire as closed boxes. Glue them on each other, one by one. Look from two sides each time: the spire must stand straight."),
    ("Top", ["V", "W", "X", "Y"], I(["V", "W", "X", "Y"], ["U3"], {"W": (0, 0, 6), "X": (0, 0, 12), "Y": (0, 0, 24)}), (35, 18), "Glue the third floor V, the cabin W and the roof X. Roll the antenna Y tightly round a toothpick and glue the last turn. The toothpick stays inside. Push it through the holes in the roof and the cabin and glue it."),
    ("Finished", [], I(ev), (24, 8), "Glue the top on the spire. Your iron tower is ready!")]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
