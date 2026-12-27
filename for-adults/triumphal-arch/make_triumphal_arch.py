# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Grand Triumphal Arch, 1:300, inspired by the Arc de Triomphe. Of 160 g paper. Run: uv run make_triumphal_arch.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from monument import *
STONE, LIGHT, SHADE, DEEP, JOINT, PAVE, RED, FLAME = "#E6D9BF", "#F3EAD6", "#CDBB9A", "#A8936F", "#C4B391", "#CFC8BC", "#B8543F", "#F09A3E"
W, D, H = 75, 37, 121; BIG, SMALL = (24.5, 72, 24.5), (14, 46, 14)

def person(x, h, spear=0, wings=False, arm=0):
    """simple standing figure, as one shape; its feet are at z = 0"""
    k = h/24; q = lambda *p: Polygon([(x+a*k, b*k) for a, b in p])
    g = [q((-4, 0), (4, 0), (2.6, 11), (3.3, 18), (-3.3, 18), (-2.6, 11)), Point(x, 21*k).buffer(2.5*k), q((-1, 17), (1, 17), (1, 20), (-1, 20))]
    if arm: g.append(LineString([(x+2.4*arm*k, 17*k), (x+6*arm*k, 21*k), (x+7.4*arm*k, 27*k)]).buffer(.95*k))
    if spear: g += [LineString([(x+spear*4.6*k, 0), (x+spear*4.6*k, 27*k)]).buffer(.55*k), LineString([(x, 14*k), (x+spear*4.6*k, 13*k)]).buffer(.9*k), q((spear*4.6-1.3, 26.5), (spear*4.6+1.3, 26.5), (spear*4.6, 30))]
    if wings: g += [q((s*1.5, 13), (s*4.5, 11), (s*8.5, 15), (s*11, 24), (s*10, 31), (s*6.5, 26), (s*2, 18.5)) for s in (-1, 1)]
    return unary_union(g)
def group(kind):
    """back layer and front layer of a sculpture group, 33 mm wide"""
    if kind == 0: b = [person(0, 27, wings=True, arm=1), person(-9.5, 20, spear=-1), person(9.5, 20, spear=1)]; f = [person(-4.6, 18, arm=-1), person(5, 17), person(0, 13)]
    else: b = [person(0, 28, spear=1), person(-8.5, 22, arm=-1), person(9.8, 21)]; f = [person(-9, 14), person(-1.5, 18, arm=1), person(8, 15)]
    out = []
    for g, w in ((b, 15.5), (f, 13.5)): u = unary_union(g+[box(-w, 0, w, 3.4)]).buffer(2.4).buffer(-1.5).intersection(box(-20, 0, 20, 60)); u = max(getattr(u, "geoms", [u]), key=lambda t: t.area); out.append((Polygon(u.exterior).simplify(.06), g))
    return out
def build():
    s = Gate(file="triumphal-arch", title="Grand Triumphal Arch", sub="1:300 paper model of a monumental stone arch, for adults", inspired="Inspired by the Arc de Triomphe in Paris. Not made or approved by its owner or operator.", accent="#8C6D3F", packing=(1.8, 2.), order=ORDER)
    s.simple(["17 cm high, on a base of 19 x 11 cm."], ["All the passages are open: you can look through in both directions."])
    a, za, ha = BIG; b, zb, hb = SMALL; fr = []; sd = []; va = []
    for v in ("front", "back"):
        fr += stones(v, W, 0, H, 5.5, 13, JOINT)+[fl(v, R(-W, 0, W, 5), SHADE), fl(v, R(-W, za-3, W, za), SHADE), fl(v, R(-W, za-.9, W, za), LIGHT)]+shapes(v, ring(*BIG, 4.6), LIGHT)
        fr += [ln(v, ((a)*math.cos(t), za+a*math.sin(t)), ((a+4.6)*math.cos(t), za+(a+4.6)*math.sin(t)), c=DEEP) for t in np.linspace(.12, math.pi-.12, 15)]+[fl(v, [(-2.6, za+ha-.5), (2.6, za+ha-.5), (3.8, za+ha+7), (-3.8, za+ha+7)], SHADE)]
        for g in (-1, 1): fr += shapes(v, unary_union([Polygon([(g*(y), z) for y, z in ((9, 100), (13, 98.4), (22, 94), (27, 86), (30, 82), (31, 87), (27, 96), (18, 101.5))]), Polygon([(g*y, z) for y, z in ((18, 100), (30, 98), (36, 101), (27, 103.5))]), Point(g*10.4, 101.6).buffer(1.9)]), DEEP)
        fr += [fl(v, R(-W, 106, W, 117), SHADE), fl(v, R(-W, 107.2, W, 115.8), LIGHT)]+[k for i, y in enumerate(np.arange(-70, 71, 5.6)) for k in shapes(v, affinity.translate(person(0, 7.4, arm=(1, -1, 0)[i % 3]), y, 107.4), DEEP)]
    for v in ("left", "right"):
        sd += stones(v, D, 0, H, 5.5, 13, JOINT)+[fl(v, R(-D, 0, D, 5), SHADE), fl(v, R(-D, za-3, D, za), SHADE), fl(v, R(-D, za-.9, D, za), LIGHT)]+shapes(v, ring(*SMALL, 3.6), LIGHT)+[fl(v, [(-2, 59.6), (2, 59.6), (2.8, 65), (-2.8, 65)], SHADE)]
        sd += [fl(v, R(-28, 78, 28, 100), LIGHT), fl(v, R(-26.4, 79.6, 26.4, 98.4), SHADE)]+[k for i, y in enumerate((-20, -12, -4, 4, 12, 20)) for k in shapes(v, affinity.translate(person(0, 13, arm=(1, 0, -1)[i % 3], spear=(0, 1, 0)[i % 3]), y, 80), DEEP)]
        sd += [fl(v, R(-D, 106, D, 117), SHADE), fl(v, R(-D, 107.2, D, 115.8), LIGHT)]+[k for i, y in enumerate(np.arange(-30.8, 31, 5.6)) for k in shapes(v, affinity.translate(person(0, 7.4, arm=(1, -1, 0)[i % 3]), y, 107.4), DEEP)]
    for v in ("left", "right"):          # inner walls of the big passage: names as fine lines
        for x0, x1 in ((-34, -18), (18, 34)): va += [fl(v, R(x0, 8, x1, 60), LIGHT)]+[ln(v, (x0+1.5, z), (x1-1.5, z), w=.3, c=DEEP) for z in np.arange(11, 59, 2.4)]
        va += [fl(v, R(-D, 68, D, 72), SHADE)]
    s.gate(W, D, H, BIG, SMALL, STONE, STONE, fr, sd, va)
    for f in [f for k in ("M", "N1", "N2") for f in s.pieces[k].faces if abs(f.n[2]) > .1]:       # coffers with rosettes on the vaults
        P = Polygon(f.p2); (x0, y0, x1, y1) = P.bounds; e = max(zip(f.p2, f.p2[1:]+f.p2[:1]), key=lambda e: math.dist(*e)); u = unit(V(*e[1])-V(*e[0])); w = V(-u[1], u[0]); L = math.dist(*e); d = P.area/L; n = round(L/8.3); o = V(*e[0])
        f.coffer = [([tuple(o+u*(L*(i+.5)/n+p*L/n*.37)+w*(d/2+q*d*.34)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [tuple(o+u*(L*(i+.5)/n+1.5*math.cos(t))+w*(d/2+1.5*math.sin(t))) for t in np.arange(10)*math.pi/5]) for i in range(n)]
    ground = [fl("top", R(-55, -95, 55, 95), PAVE)]+[fl("top", [(r*math.cos(t), r*math.sin(t)) for t in (i*math.pi/6-.13, i*math.pi/6+.13) for r in ((0, 130) if t < i*math.pi/6 else (130,))], LIGHT) for i in range(12)]
    ground += [fl("top", R(x0*g, y0*k, x1*g, y1*k), SHADE) for g in (-1, 1) for k in (-1, 1) for x0, x1, y0, y1 in ((b, D, a, W),)]+[fl("top", R(-9, -5, 9, 5), DEEP), fl("top", disc(0, 0, 3), FLAME)]
    s.cover_box("G", "Base", (-54, 54, -94, 94), 0, (-54, 54, -94, 94), -7, SHADE, ground, corner=5)
    den = lambda v, w, z0, z1, n: [fl(v, R(p+.6, z0, q-.6, z1), DEEP) for p, q in spans(-w, w, n)]
    s.cover_box("K", "Cornice", (-41.5, 41.5, -79.5, 79.5), 121.3, (-37.4, 37.4, -75.4, 75.4), 114.8, LIGHT, [k for v, w, n in (("front", 74, 50), ("back", 74, 50), ("left", 36, 24), ("right", 36, 24)) for k in den(v, w, 115.6, 117.6, n)], corner=4)
    at = []
    for v, w, n in (("front", 73, 11), ("back", 73, 11), ("left", 35, 5), ("right", 35, 5)):
        at += [fl(v, R(-w, 121, w, 126), SHADE), fl(v, R(-w, 145, w, 149), SHADE)]
        for p, q in spans(-w+2, w-2, n): m = (p+q)/2; at += [fl(v, disc(m, 135.6, 4.9), LIGHT), fl(v, disc(m, 135.6, 3.5), DEEP), fl(v, disc(m, 135.6, 1.4, 12), LIGHT), fl(v, R(q-1, 127.2, q+1, 144), LIGHT)][:4 if q < w-3 else 3]
    s.cover_box("T", "Attic", (-35, 35, -73, 73), 149, (-35, 35, -73, 73), 121.3, STONE, at, flaps=6)
    s.cover_box("Q", "Upper cornice", (-38.5, 38.5, -76.5, 76.5), 149.3, (-35.3, 35.3, -73.3, 73.3), 143.8, LIGHT, [k for v, w, n in (("front", 72, 48), ("back", 72, 48), ("left", 34, 23), ("right", 34, 23)) for k in den(v, w, 144.6, 146.4, n)]+[fl("top", R(-34, -72, 34, 72), PAVE)], corner=4)
    s.cover_box("E", "Roof terrace", (-24, 24, -60, 60), 157, (-24, 24, -60, 60), 149.3, STONE, [k for v, w, n in (("front", 60, 24), ("back", 60, 24), ("left", 24, 10), ("right", 24, 10)) for k in den(v, w, 151, 155.6, n)]+[fl("top", R(-20, -56, 20, 56), PAVE), fl("top", R(-9, -9, 9, 9), DEEP)], flaps=5)
    i = 0
    for g, v in ((-1, "front"), (1, "back")):
        for k in (-1, 1):
            i += 1; y = k*49.7; X = lambda d: sorted((g*D, g*(D+d)))
            s.block(f"P{i}", f"Pedestal {i}", (boxsec(*X(7), y-17, y+17, 0), boxsec(*X(6), y-16, y+16, 22)), LIGHT, "body", [fl(v, R(y-13, 6, y+13, 17), SHADE)]+[ln(v, (y-11, z), (y+11, z), w=.3, c=DEEP) for z in (9, 11.5, 14)], h=4.5)
            for lay, (gm, fig) in enumerate(group(i % 2)):
                q = list(gm.exterior.coords)[:-1]; n = len(q); kf = next(j for j in range(n) if q[j][1] < .01 and q[(j+1) % n][1] < .01 and abs(q[j][0]-q[(j+1) % n][0]) > 15)
                art = [c for f in fig for c in shapes(v, affinity.translate(f.buffer(-.55), y, 22), LIGHT if lay else STONE)]
                s.plate(f"{'JR'[lay]}{i}", f"Sculpture {i}, {('back', 'front')[lay]} layer", [(g*(D+.8+lay*2), y+p, 22+z) for p, z in q], (g, 0, 0), kf, DEEP if not lay else SHADE, "body", None, art)
            s.plate(f"C{i}", f"Relief {i}", [(g*(D+.7), y+p, z) for p, z in ((-19, 79), (19, 79), (19, 100), (-19, 100))], (g, 0, 0), 2, LIGHT, "body", None, [fl(v, R(y-17, 81, y+17, 98), SHADE)]+[c for j, p in enumerate((-13, -6.5, 0, 6.5, 13)) for c in shapes(v, affinity.translate(person(0, 12.4, arm=(0, 1, 0, -1, 0)[(j+i) % 5], spear=(1, 0, 0, 0, -1)[j]), y+p, 81.3), DEEP)])
    s.spot("K", "T", -35, 35, -73, 73); s.spot("Q", "E", -24, 24, -60, 60); s.place(*[(f"P{j}", "G") for j in "1234"], ("P1", "A"), ("P2", "A"), ("P3", "B"), ("P4", "B")); return s
ORDER = "R2 B N2 A C1 J1 P4 C3 C4 J2 R4 M K J3 R3 R1 Q T G C2 J4 E P3 N1 P1 P2".split()
def coffers(s):
    s.paint()
    for pc in s.pieces.values():
        for f in pc.faces:
            for p, r in getattr(f, "coffer", []):
                for pts, col in ((p, DEEP), (r, LIGHT)): a = (pts, col, INK, .1, True); f.art.append(a); f.layers[id(a)] = 900+(col == LIGHT)
def words(s):
    I = s.items; ev = list(s.pieces); q = lambda k: [k+i for i in "1234"]; core = ["M", "N1", "N2"]; walls = core+["A", "B"]; dx = lambda ks, d, z=0: {k: (-d if k[1] in "12" else d, 0, z) for k in ks}
    s.cover = [(I(ev), (32, 16), (108, 66, 180, 126)), (I(ev), (62, 34), (152, 5, 90, 57))]
    s.steps = [
    ("Passages", core, I(core, [], {"N1": (0, 14, 0), "N2": (0, -14, 0)}), (32, 18), "Fold the big passage M into an arch, with the print inside. The dotted lines fold forward. Do the same with the side passages N1 and N2. Fold all their flaps away from the print, and glue N1 and N2 behind the openings of M."),
    ("Walls", ["A", "B"], I(["A", "B"], core, {"A": (-26, 0, 0), "B": (26, 0, 0)}), (32, 18), "Fold the walls A and B at the corner. Glue A on the front flaps of M and on the flaps of N1. Start at the feet and end at the top of the arch. Then glue B at the back in the same way, and close the two corners."),
    ("Base", ["G"], I(walls, ["G"], {k: (0, 0, 26) for k in walls}), (32, 24), "Fold the edges of the base G down and glue the corners. Fold the bottom flaps of the walls and passages inside. Glue the arch on the four dark squares."),
    ("Cornice and attic", ["K", "T"], I(["K", "T"], walls+["G"], {"K": (0, 0, 16), "T": (0, 0, 38)}), (32, 24), "Fold the top flaps of the walls in. Fold the sides of the cornice K down, glue the corners and glue K on the walls like a lid. Glue the corners of the attic T, fold its lower flaps in and glue it on the outline."),
    ("Roof", ["Q", "E"], I(["Q", "E"], walls+["G", "K", "T"], {"Q": (0, 0, 14), "E": (0, 0, 30)}), (32, 28), "Make the upper cornice Q in the same way as K and glue it on the attic. Make the roof terrace E and glue it on the outline."),
    ("Pedestals and reliefs", q("P")+q("C"), I(q("P")+q("C"), walls+["G", "K", "T", "Q", "E"], dx(q("P")+q("C"), 16)), (32, 14), "Glue the four pedestals P as closed boxes and set them against the walls, on their outlines. Fold the reliefs C double, glue them, and glue them above the pedestals, just over the stone band."),
    ("Sculptures", q("J")+q("R"), I(q("J")+q("R"), walls+["G", "K", "T", "Q", "E"]+q("P")+q("C"), dx(q("J"), 10)|dx(q("R"), 24)), (32, 14), "Fold each sculpture double at the bottom, glue the layers together and cut out the shape when it is dry. Glue the back layer J on the wall above the pedestal. Glue the front layer R on it, with a small roll of paper between the two if you want more depth."),
    ("Finished", [], I(ev), (55, 22), "Your arch is ready. Put a small lamp behind it, and look through the passages.")]
if __name__ == "__main__":
    s = build(); words(s); real = s.paint; s.paint = lambda: (setattr(s, "paint", real), coffers(s)); s.main(HERE)
