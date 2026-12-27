# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Pink Butterfly Mask for children, on one A4 page. Run: uv run make_butterfly_mask.py   Sizes in mm."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from mask import *

EDGE, GOLD, BODY = "#D6337C", "#FFD9E6", "#8E1F5C"
UP = ["#FFC2D6", "#FF9EBF", "#F78FC4", "#FF86B0", "#FFA9CB", "#E9A6E4"]
LOW = ["#E9A6E4", "#FFA9CB", "#FF86B0", "#FF9EBF", "#FFC2D6"]
SIDE, T0, T1 = 88, 16, -10                          # the flaps for the straps
# right half: upper wing, flap edge, lower wing
UPPER = smooth([(5, 26), (20, 37), (44, 57), (76, 69), (108, 71), (130, 61), (133, 44), (124, 29), (106, 24), (SIDE, T0)])
LOWER = smooth([(SIDE, T1), (103, -19), (113, -33), (107, -49), (88, -58), (64, -57), (42, -48), (25, -34), (8.5, -14)])
WING = Polygon([(0, 26)] + UPPER + LOWER + [(0, -14)]).buffer(0)
TRUNK = Polygon(smooth([(0, 38), (6, 35), (7.5, 28), (6, 20), (8, 8), (7, -10), (5, -28), (0, -38), (-5, -28), (-7, -10), (-8, 8), (-6, 20), (-7.5, 28), (-6, 35), (0, 38)])).buffer(0)
FEELER = LineString(smooth([(2, 33), (7, 48), (17, 61), (27, 66)])).buffer(2.3).union(Point(28, 66).buffer(4.8))
flip = lambda g: Polygon(mirror(list(g.exterior.coords))).buffer(0)
MASK = unary_union([WING, flip(WING), TRUNK, FEELER, flip(FEELER)])
assert MASK.geom_type == "Polygon" and not MASK.interiors
OUT = list(MASK.exterior.coords)[:-1]
HOLES = [oval(s * EYE, 0, EW, EH) for s in (-1, 1)]

def wing_art():
    inner = WING.buffer(-8).buffer(-3).buffer(3); eye = Polygon(oval(EYE, 0, EW + 6, EH + 6)); a = geo(WING, EDGE)
    def cells(t0, t1, cols):
        out = []
        for i, c in enumerate(cols):
            r = [math.radians(t0 + (t1 - t0) * (i + k) / len(cols)) for k in (0, .5, 1)]
            w = Polygon([(EYE, 0)] + [(EYE + 200 * math.cos(t), 200 * math.sin(t)) for t in r])
            g = inner.intersection(w).difference(eye.buffer(2.5)).buffer(-3.6).buffer(2.6)
            g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
            out += geo(g, c)
            core = g.buffer(-5.5)                    # a light drop inside each cell
            if not core.is_empty:
                core = max(getattr(core, "geoms", [core]), key=lambda q: q.area)
                if core.area > 40: out += geo(core.buffer(1), "#FFEAF2")
        return out
    a += cells(112, 8, UP) + cells(-12, -118, LOW)
    rim = WING.buffer(-4.2).exterior                 # white dots along the edge
    n = int(rim.length / 9.5)
    for k in range(n):
        q = rim.interpolate(k * rim.length / n)
        if q.x > 32 and not (q.x < 100 and -24 < q.y < 28): a.append(P(circle(q.x, q.y, 1.9), WHITE))
    return a + geo(eye.intersection(WING), GOLD)
def art():
    r = wing_art(); a = r + [(mirror(p), *k) for p, *k in r]
    for g in (FEELER, flip(FEELER)): a += geo(g, BODY)
    a += [P(circle(s * 28, 66, 2.6), GOLD) for s in (-1, 1)] + geo(TRUNK, BODY)
    for y in (-4, -12, -20, -28): a.append(line([(-6, y), (0, y - 2), (6, y)], .3)); a[-1] = P([(-4.2, y), (0, y - 2.6), (4.2, y), (3.6, y + 2.6), (0, y), (-3.6, y + 2.6)], GOLD)
    return a + [star(0, 11, 5, fill=GOLD, stroke=INK), P(circle(-2.6, 31, 1.2), WHITE), P(circle(2.6, 31, 1.2), WHITE), line(smooth([(-2.4, 27.4), (0, 26), (2.4, 27.4)]), .5)]

def build():
    g = MaskPage("Mask and straps"); p = Part(g, "Mask"); f = place(148.5, 125); p.face(OUT, art(), f)
    flaps(g, p, f, SIDE, T1, T0, "#F7B3CF")
    for h in HOLES: hole(g, p, f, h)
    strap(g, "Strap A", place(30, 36), 212, 0, ((100, 11), "STRAP A"), True, top=[200], colour="#FFE6EF")
    strap(g, "Strap B", place(30, 8), 212, 0, ((56, 11), "STRAP B: cut only the slit that fits"), True, top=[104 + 10 * k for k in range(9)], colour="#FFE6EF")
    return [g]
def draw_model(pen, X, Y, _):
    worn(pen, X + 7, 134, .56, [(OUT, HOLES, art(), lambda x, y: (x, y), 1)]); hook_picture(pen, X + 7, 18)
if __name__ == "__main__":
    setup(HERE, "butterfly-mask", "Pink Butterfly Mask", "An easy mask for children to print, cut and wear", "#D6337C", "26.6 cm wide. For heads of 48 to 56 cm.", [
        ("Colour", "the black and white page before you cut anything."),
        ("Cut out", "the mask and the two straps. Leave the two flaps on the mask. The body of the butterfly hangs free over your nose."),
        ("Eyes:", "an adult cuts out the two eye holes."),
        ("Fold", "the two flaps back, between the big and the small wings."),
        ("Glue", "the grey end of strap A behind one flap and strap B behind the other, with the coloured side of the straps outside. Let them dry."),
        ("Fit:", "cut the short slit in strap A. Hold the mask on, see which number of strap B reaches it, and cut only that slit."),
        ("Wear it:", "hook the two slits into each other behind your head."), SAFE], build, draw_model)
    mc.main()
