# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Orange Comet: an original paper jet on A4. Run: uv run make_jet.py   Sizes in mm.
Model axes: x right, y forward, z up; fuselage from y=0 (tail) to y=LEN, then the nose."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from scene import *

CREAM, TEAL, ORANGE, YELLOW, DARK, GLASS, WHITE_, INK = "#F6F1E4", "#1F7A8C", "#F07F2E", "#F9C846", "#2B3A4A", "#A9DDEB", "#FFFFFF", "#2B3A4A"
W, LEN, NOSE = 22, 110, 50
SL = math.hypot(NOSE, W / 2)                       # nose triangle height
WING = [(-80, 0), (80, 0), (80, 14), (24, 54), (11, 78), (-11, 78), (-24, 54), (-80, 14)]
TAIL = [(-42, 0), (42, 0), (42, 9), (11, 26), (-11, 26), (-42, 9)]
WING_Y, TAIL_Y = 28, -1
FIN = [(0, 0), (40, 0), (15, 38), (0, 38)]         # x=0 is the rear edge
CB, CL, CA, CH, CAN_Y = 16, 46, 28, 12, 60         # canopy: width, length, apex position, height
BASE, SIDE, TOP, SW = 60, 50, 20, 40               # display stand

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, **k})
def box_(x0, y0, x1, y1, fill, **k): return P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, **k)
def comet(cx, cy, r):
    return [P([(cx - r * .8, cy - r * .5), (cx, cy - r * 3.4), (cx + r * .8, cy - r * .5)], YELLOW), P(circle(cx, cy, r), ORANGE), P(circle(cx, cy, r * .5), CREAM)]

def body(i):
    """0 left, 1 top, 2 right, 3 bottom; y runs to the nose"""
    a = [box_(0, 0, W, LEN, CREAM, stroke=None), box_(0, 0, W, 7, DARK), box_(0, 7, W, 11, ORANGE), box_(0, LEN - 8, W, LEN - 4, ORANGE)]
    if i in (0, 2):
        m = (lambda x: W - x) if i == 0 else (lambda x: x)     # x = 0 is the top edge
        q = lambda *p: [(m(x), y) for x, y in p]
        a.append(P(q((8, 11), (14, 11), (14, 72), (8, 80)), TEAL))
        a.append(P(q((7, 80), (17, 74), (17, 88), (7, 94)), DARK))      # air intake
        for y in (24, 38, 52): a.append(P(q((3, y), (6, y), (6, y + 8), (3, y + 8)), YELLOW))
    elif i == 1:
        a += [P([(8, 11), (14, 11), (14, 56), (8, 56)], TEAL), box_(W / 2 - CB / 2, CAN_Y, W / 2 + CB / 2, CAN_Y + CL, WHITE_)]
    else:
        a += [box_(0, WING_Y, W, WING_Y + 78, WHITE_), box_(0, 0, W, 25, WHITE_)]          # places of the wings
    return a

TIP = [(0, 0), (W, 0), (W / 2, SL)]
def nose(i):
    k = lambda y: W / 2 * y / SL
    band = lambda a, b, c: P([(k(a), a), (W - k(a), a), (W - k(b), b), (k(b), b)], c)
    return [P(TIP, CREAM, stroke=None), band(24, 28, TEAL), P([(k(28), 28), (W - k(28), 28), (W / 2, SL)], ORANGE)]

CAP = [(0, 0), (W, 0), (W, W), (0, W)]
def cap():
    c = W / 2
    return [P(CAP, DARK, stroke=None), P(circle(c, c, 9), ORANGE), P(circle(c, c, 6.2), YELLOW), P(circle(c, c, 3), CREAM)]

def wing(top):
    a = [P(WING, CREAM, stroke=None), P([(-80, 0), (80, 0), (80, 5), (-80, 5)], TEAL)]
    for s in (-1, 1):
        q = lambda *p: [(s * x, y) for x, y in p]
        a.append(P(q((80, 5), (80, 14), (66, 24), (66, 5)), ORANGE))
        a.append(P(q((58, 5), (62, 5), (62, 26.86), (58, 29.71)), YELLOW))
        a.append(P(q((11, 69), (11, 78), (24, 54), (62, 26.86), (58, 24), (20, 50)), TEAL))
        a += comet(s * 40, 25, 5.5) if top else [P(circle(s * 40, 20, 6), YELLOW), P(circle(s * 40, 20, 3), ORANGE)]
    return a + [box_(-11, 0, 11, 78, WHITE_)] + ([] if top else [box_(-11, 20, 11, 40, None)])

def tail():
    a = [P(TAIL, CREAM, stroke=None)]
    for s in (-1, 1):
        a.append(P([(s * 42, 0), (s * 42, 9), (s * 30, 15.58), (s * 30, 0)], ORANGE))
        a.append(P([(s * 26, 0), (s * 26, 17.77), (s * 22, 19.97), (s * 22, 0)], TEAL))
    return a + [box_(-11, 0, 11, 26, "#FFFFFF")]

def fin():
    e = lambda y: 40 - 25 * y / 38
    return [P(FIN, CREAM, stroke=None), P([(0, 28), (e(28), 28), (15, 38), (0, 38)], ORANGE), P([(0, 24), (e(24), 24), (e(28), 28), (0, 28)], TEAL)] + \
           [P(circle(14, 12, 6), YELLOW), P(circle(14, 12, 3), ORANGE)]

CORN = [(-CB / 2, 0, 0), (CB / 2, 0, 0), (CB / 2, CL, 0), (-CB / 2, CL, 0)]
APEX = (0, CA, CH)
def can_tri(i):
    """canopy triangle i: base edge length, foot of the apex, height, 3D frame"""
    p, q = CORN[i], CORN[(i + 1) % 4]; L = math.dist(p, q); u = norm(sub(q, p)); d = sub(APEX, p)
    x = sum(a * b for a, b in zip(d, u)); r = tuple(a - x * b for a, b in zip(d, u))
    return L, x, math.hypot(*r), p, u, norm(r)
def can_art(i):
    L, x, h, *_ = can_tri(i); t = [(0, 0), (L, 0), (x, h)]
    s = lambda k: [(px + (x - px) * k, py + (h - py) * k) for px, py in t[:2]]
    a, b = s(.14)
    return t, [P(t, GLASS, stroke=None), P([t[0], t[1], b, a], DARK)]

def build():
    out = []
    g = Page("Fuselage and wing"); out.append(g)
    p = Part(g, "Fuselage"); X0, Y0 = 16, 35
    for i in range(4):
        x = X0 + i * W
        p.face([(0, 0), (W, 0), (W, LEN), (0, LEN)], body(i), place(x, Y0)); p.face(TIP, nose(i), place(x, Y0 + LEN))
        p.folds.append(((x, Y0 + LEN), (x + W, Y0 + LEN)))
        p.tab((x + W, Y0 + LEN), (x + W / 2, Y0 + LEN + SL), 4, 4 / math.tan(2 * math.atan(W / 2 / SL)) + 1, 6)
        if i: p.folds.append(((x, Y0), (x, Y0 + LEN)))
    p.tab((X0 + 4 * W, Y0), (X0 + 4 * W, Y0 + LEN), 7, 3, 3)
    x, y = X0 + W, Y0 - W
    p.face(CAP, cap(), place(x, y)); p.folds.append(((x, Y0), (x + W, Y0)))
    p.tab((x, y), (x + W, y), 5, 3, 3); p.tab((x + W, y), (x + W, Y0), 6, 3, 3); p.tab((x, Y0), (x, y), 6, 3, 3)
    p.cuts.append(((X0 + 1.5 * W, Y0 + 1.5), (X0 + 1.5 * W, Y0 + 42.5))); g.note(X0 + 3.5 * W, Y0 + 66, "WING", size=7, align="c"); g.note(X0 + 3.5 * W, Y0 + 12, "TAIL WING", size=7, align="c"); g.note(X0 + 1.5 * W, Y0 + 82, "COCKPIT", size=7, align="c")
    g.note(X0 + 1.5 * W + 2.4, Y0 + 29, "cut: slot for the fin", size=6, rot=90, align="c", col=(1, 1, 1)); g.note(13, 90, "FUSELAGE", size=8, rot=90, align="c")
    w = Part(g, "Wing"); wx, wy = 200, 103
    w.face(WING, wing(True), place(wx, wy)); w.face(WING, wing(False), place(wx, wy, math.pi)); w.folds.append(((wx - 80, wy), (wx + 80, wy)))
    g.note(wx, wy + 40, "FUSELAGE", size=7, align="c", rot=90); g.note(wx, wy - 31, "STAND", size=7, align="c")
    g.note(150, 188, "WING: fold in the middle, glue both halves together.", size=8)

    g = Page("Tail, fin, cockpit and stand"); out.append(g)
    w = Part(g, "Tail wing"); x, y = 62, 160
    w.face(TAIL, tail(), place(x, y)); w.face(TAIL, tail(), place(x, y, math.pi)); w.folds.append(((x - 42, y), (x + 42, y)))
    g.note(x, y - 34, "TAIL WING: fold in the middle, glue together.", size=8, align="c")
    f = Part(g, "Fin"); x, y = 160, 145
    for s in (1, -1):
        m = lambda a, b, s=s, x=x, y=y: (x + s * a, y + b)
        f.face(FIN, fin(), m); e = (m(0, 0), m(40, 0)); f.tab(*(e if s > 0 else e[::-1]), 7, 2, 2); f.valleys.append(f.folds.pop())
    f.folds.append(((x, y), (x, y + 38)))
    g.note(x, y - 14, "FIN: fold in the middle, glue together.", size=8, align="c")
    g.note(x, y - 19, "Dotted line: fold the two flaps outwards.", size=8, align="c")
    c = Part(g, "Canopy"); ax, ay = 245, 155; T = [can_tri(i) for i in range(4)]
    order, r = [1, 2, 3, 0], [math.dist(APEX, q) for q in CORN]
    ang = [math.acos((r[i]**2 + r[(i+1) % 4]**2 - T[i][0]**2) / (2 * r[i] * r[(i+1) % 4])) for i in range(4)]
    phi = math.pi / 2 + (2 * math.pi - sum(ang)) / 2
    for n, i in enumerate(order):
        a = (ax + r[i] * math.cos(phi), ay + r[i] * math.sin(phi)); phi += ang[i]; j = (i + 1) % 4
        b = (ax + r[j] * math.cos(phi), ay + r[j] * math.sin(phi))
        t, art = can_art(i); c.face(t, art, place(*a, math.atan2(b[1] - a[1], b[0] - a[0])))
        c.tab(a, b, 5, 5.3, 5.3)
        if n: c.folds.append((a, (ax, ay)))
    c.tab(b, (ax, ay), 4, 3, 9)
    g.note(ax, ay - 38, "COCKPIT", size=8, align="c")
    s = Part(g, "Stand"); x, y = 38, 55
    for k, (L, col) in enumerate(((BASE, DARK), (SIDE, TEAL), (TOP, "#FFFFFF"), (SIDE, TEAL))):
        s.face([(0, 0), (L, 0), (L, SW), (0, SW)], stand(k, L, col), place(x, y))
        if k: s.folds.append(((x, y), (x, y + SW)))
        x += L
    s.tab((x, y), (x, y + SW), 8, 3, 3)
    g.note(38, y + SW + 3, "STAND: fold into a ring and glue.", size=8)
    return out

def stand(k, L, col):
    a = [box_(0, 0, L, SW, col, stroke=None)]
    return a + ([box_(L / 2 - 4, 0, L / 2 + 4, SW, ORANGE)] if k in (1, 3) else [])

def draw_model(pen, X, Y, S):
    s = Scene(pen, X + 37, Y + 6, .88, 152, INK)
    h = math.sqrt(SIDE**2 - ((BASE - TOP) / 2)**2); z = h; my = 58; d = (BASE - TOP) / 2
    rect = lambda L: [(0, 0), (L, 0), (L, SW), (0, SW)]
    slope = lambda sg: (0, sg * d / SIDE, h / SIDE)
    s.face((-SW/2, my - BASE/2, 0), (0, 1, 0), (1, 0, 0), rect(BASE), stand(0, BASE, DARK), True)
    s.face((SW/2, my - BASE/2, 0), slope(1), (-1, 0, 0), rect(SIDE), stand(1, SIDE, TEAL), True)
    s.face((-SW/2, my + BASE/2, 0), slope(-1), (1, 0, 0), rect(SIDE), stand(1, SIDE, TEAL), True)
    s.face((0, TAIL_Y, z), (1, 0, 0), (0, 1, 0), TAIL, tail()); s.face((0, WING_Y, z), (1, 0, 0), (0, 1, 0), WING, wing(True))
    R, U, a = (1, 0, 0), (0, 0, 1), W / 2
    s.face((-a, 0, z), R, U, CAP, cap())
    for i, (o, u, n) in enumerate((((-a, 0, z), U, (-1, 0, 0)), ((-a, 0, z + W), R, U), ((a, 0, z + W), (0, 0, -1), R), ((a, 0, z), (-1, 0, 0), (0, 0, -1)))):
        s.face(o, u, (0, 1, 0), [(0, 0), (W, 0), (W, LEN), (0, LEN)], body(i))
        s.face((o[0], LEN, o[2]), u, tuple((NOSE * q - a * p) / SL for p, q in zip(n, (0, 1, 0))), TIP, nose(i))
    t = z + W
    s.face((0, 2, t), (0, 1, 0), U, FIN, fin())                                   # right side of the fin
    flip = lambda art: [([(-x, y) for x, y in p], *r) for p, *r in art]
    s.face((0, 2, t), (0, -1, 0), U, [(-x, y) for x, y in FIN], flip(fin()))      # left side
    for i in range(4):
        L, x, hh, p, u, v = can_tri(i); o, art = can_art(i); s.face((p[0], p[1] + CAN_Y, t), u, v, o, art)

if __name__ == "__main__":
    mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "fighter-jet", "Orange Comet Jet", "#D9651A"
    mc.SUBTITLE, mc.SIZE_NOTE = "A fighter jet to print, cut, fold and glue", "Finished size: about 16 cm long and 16 cm wide, on a stand."
    mc.NEED = ""; mc.build, mc.draw_model = build, draw_model
    mc.STEPS = mc.STEPS[:3] + [
        ("Fin:", "glue the halves together, but not the two flaps. Cut the slot in the fuselage. Push the flaps through it and glue them flat on the inside, straight edge to the rear."),
        ("Fuselage:", "fold it into a long box and glue the long flap. Close the pointed nose, one small flap at a time. Close the back with the square engine."),
        ("Wings:", "fold the wing and the tail wing in the middle and glue the halves together. Press them flat under a book."),
        ("Put together:", "glue the wing and the tail wing under the fuselage, on their white marks. Narrow ends point to the nose."),
        ("Cockpit:", "close it, fold the flaps in and glue it on its white mark, the steep end to the nose." ),
        ("Stand:", "make the ring and glue its small white top under the wing, on the mark."),
    ]
    mc.main()
