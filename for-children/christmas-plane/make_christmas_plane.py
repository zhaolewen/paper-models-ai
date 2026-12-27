# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Santa's Red-Nose Plane: an easy original paper model on A4. Run: uv run make_christmas_plane.py   Sizes in mm.
Model axes: the plane flies towards -x, z is up, -y is the side you see in the picture."""
import math, sys
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from scene import *
from make_castle import star

RED, GREEN, GOLD, WHITE, SKIN, BLACK, BROWN, TAN, LIGHT, ICE, INK = "#CF3A32", "#2F7A56", "#F2BE4A", "#FFFFFF", "#F6CDAA", "#33302E", "#A9744A", "#E2BC8C", "#FFE79A", "#CFE6F2", "#4A3630"
L, W, H, F, HT = 120, 36, 36, 65, 14               # body: length, width, height, flat part of the bottom, height at the tail
SLP = math.hypot(L - F, H - HT)                    # sloping part of the bottom
SIDE = [(0, 0), (F, 0), (L, H - HT), (L, H), (0, H)]
NOSE_Z, WX = 12, 60                                # propeller height; back edge of the wing
SB, SH, HAT = 24, 25, 28                           # Santa: width, height, hat
G, GH = 36, 34                                     # present

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, **k})
def box_(x0, y0, x1, y1, fill, **k): return P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, **k)
def rect(w, h): return [(0, 0), (w, 0), (w, h), (0, h)]
def st(x, y, r, c=GOLD): return star(x, y, r, fill=c, stroke=INK)
def flip(art, w=0): return [([(w - x, y) for x, y in p], *r) for p, *r in art]
def cut(pts, outline, fill):
    """the part of a shape that lies inside the outline"""
    g = Polygon(pts).intersection(Polygon(outline))
    return [P(list(q.exterior.coords)[:-1], fill) for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > .1]
def scallop(x0, x1, y, n, d=3.2):
    """soft snow edge from x0 to x1, hanging down from height y"""
    return [(x0 + (x1 - x0) * k / (n * 8), y - d * abs(math.sin(math.pi * k / 8))) for k in range(n * 8 + 1)]
def mirror(half): return half + [(-x, y) for x, y in half[::-1] if x]

def side_art():
    a = [P(SIDE, RED, stroke=None), box_(0, 0, 16, H, BROWN)]
    a += cut([(16, H), (L, H)] + scallop(16, L, H - 5, 8)[::-1], SIDE, WHITE) + [box_(16, 0, 22, H, GREEN), P(circle(19, 9, 2.6), GOLD)]
    for x in (34, 50, 66): a += [P(circle(x, 18, 5.6), WHITE), P(circle(x, 18, 4), LIGHT)]
    a += cut([(22, 0), (F, 0), (L, H - HT), (L, H - HT + 4), (F, 4), (22, 4)], SIDE, GOLD)
    return a + [st(85, 21, 5), st(103, 25.5, 2.8)]
def top_art(): return [P(rect(L, W), WHITE, stroke=None), box_(0, 0, 16, W, BROWN), box_(16, 0, 22, W, GREEN), box_(47 - SB / 2, W / 2 - SB / 2, 47 + SB / 2, W / 2 + SB / 2, None), box_(L - 24, 0, L, W, None)]       # places of Santa and the tail wing
def front_art():
    a = [P(rect(W, H), BROWN, stroke=None), P([(18 + 13 * math.cos(t / 18 * math.pi), 11 + 9.5 * math.sin(t / 18 * math.pi)) for t in range(36)], TAN)]
    for s in (-1, 1): a += [P(circle(18 + s * 7.5, 26, 5), WHITE), P(circle(18 + s * 6.5, 25.4, 2.6), BLACK), P(circle(18 + s * 6.5 + .9, 26.4, .8), WHITE, stroke=None)]
    return a
def back_art(): return [P(rect(W, HT), RED, stroke=None), st(W / 2, HT / 2, 4)]
def bottom_art(): return [P(rect(F, W), RED, stroke=None), box_(0, 0, 16, W, BROWN), box_(16, 0, 22, W, GREEN), box_(WX - 34, 0, WX, W, WHITE)]                      # place of the wing

def rounded(b, c, r):
    """wing outline: straight back edge, round front corners"""
    arc = [(b - r + r * math.cos(t * math.pi / 16), c - r + r * math.sin(t * math.pi / 16)) for t in range(9)]
    return [(-b, 0), (b, 0)] + arc + [(-x, y) for x, y in arc[::-1]]
WING, TAIL = rounded(75, 34, 14), rounded(36, 24, 9)
def wing_art(o, b, c, tip, middle):
    a = [P(o, GREEN, stroke=None)]
    a += cut([(b, c + 1), (-b, c + 1)] + scallop(-b, b, c - 4, max(6, int(b / 5)), 3), o, WHITE)
    for s in (-1, 1):
        a += cut([(s * (b - tip), -1), (s * (b + 9), -1), (s * (b + 9), c + 1), (s * (b - tip), c + 1)], o, WHITE)
        for k in range(-4, 6):
            x = b - tip + k * 8; z = [(s * (x + d), y) for d, y in ((0, 0), (4, 0), (4 + c * .5, c), (c * .5, c))]
            zone = Polygon([(s * (b - tip), 0), (s * (b + 9), 0), (s * (b + 9), c), (s * (b - tip), c)]).intersection(Polygon(o))
            a += cut(z, list(zone.exterior.coords), RED)
    return a + ([box_(-W / 2, 0, W / 2, c, WHITE)] if middle else [])
def wing(): return wing_art(WING, 75, 34, 18, True) + [q for s in (-1, 1) for q in (st(s * 38, 14, 8), P(circle(s * 24.5, 9, 2.2), RED), P(circle(s * 51, 9, 2.2), RED))]
def tail(): return wing_art(TAIL, 36, 24, 9, False)

ANT = mirror([(11, 0), (11, 6), (16, 12), (23, 12), (25, 16), (18, 18), (20, 24), (26, 27), (24, 31), (17, 28), (15, 34), (11, 34), (11, 21), (6, 10), (0, 8)])
def antlers(): return [P(ANT, GOLD, stroke=None)]
TREE0 = mirror([(16, 0), (9, 13), (13, 13), (6, 26), (9, 26), (0, 40)])
TSTAR = [tuple(p) for p in star(0, 40, 6)[0]]
_t = unary_union([Polygon(TREE0), Polygon(TSTAR)]); TREE = list(_t.exterior.coords)[:-1]
def tree():
    a = [P(TREE0, GREEN, stroke=None)]
    for y, w in ((13, 13), (26, 9)): a += cut([(-w, y + 3), (w, y + 3)] + scallop(-w, w, y + .8, 4, 2)[::-1], TREE0, WHITE)
    a += [P(circle(x, y, 1.9), c) for x, y, c in ((-8, 5, RED), (0, 6.5, GOLD), (8, 5, RED), (-4, 19.5, GOLD), (4, 19.5, RED), (0, 31, RED))]
    return a + [st(0, 40, 6)]
BLADE = [(-4, 0)] + [(-5.5, 18)] + [(5.5 * math.cos(math.pi - t * math.pi / 10), 22 + 6 * math.sin(t * math.pi / 10)) for t in range(11)] + [(5.5, 18), (4, 0)]
PROP = BLADE[:-1] + [(4, 0)] + [(-x, -y) for x, y in BLADE[1:-1]]
_u = unary_union([Polygon(PROP), Polygon(circle(0, 0, 10))]); PROP = list(_u.exterior.coords)[:-1]            # round hub
def prop():
    a = [P(PROP, WHITE, stroke=None)]
    for y in range(-32, 33, 8): a += cut([(-7, y), (7, y + 6), (7, y + 10), (-7, y + 4)], PROP, RED)
    return a + [P(circle(0, 0, 10), WHITE), P(circle(0, 0, 8), None)]
BALL = circle(0, 0, 8)
def ball(): return [P(BALL, "#E0261C", stroke=None), P(circle(-2.6, 3, 1.8), WHITE, stroke=None)]

def santa(k):
    """k = 0 is the face"""
    w, c = SB, SB / 2; a = [P(rect(w, SH), RED, stroke=None)]
    if k == 0:
        a.append(box_(2.5, 9, w - 2.5, 19, SKIN))
        a.append(P([(0, 19), (0, 9), (3, 4), (7.5, 1.6), (c, .8), (w - 7.5, 1.6), (w - 3, 4), (w, 9), (w, 19), (w - 3, 19), (w - 4, 12), (c, 10), (4, 12), (3, 19)], WHITE))
        a.append(P([(c, 12), (c - 6.5, 11.8), (c - 8, 9), (c - 3, 8), (c, 9.6), (c + 3, 8), (c + 8, 9), (c + 6.5, 11.8)], WHITE))
        a += [P(circle(c, 12.8, 1.8), "#E58B7B"), P(circle(c - 4.4, 15.6, 1.1), BLACK), P(circle(c + 4.4, 15.6, 1.1), BLACK)]
    elif k == 2: a.append(P([(0, 19), (w, 19)] + scallop(0, w, 8, 4, 2.5)[::-1], WHITE))
    else: a.append(P([(0, 19), (w, 19), (w, 9), (16, 5), (8, 5), (0, 9)], WHITE))
    return a + [box_(0, 19, w, SH, WHITE)]
def hat(k):
    t = [(0, 0), (SB, 0), (SB / 2, HAT)]; q = SB / 2 * .26
    return t, [P(t, RED, stroke=None), P([(SB / 2 - q, HAT * .74), (SB / 2 + q, HAT * .74), (SB / 2, HAT)], WHITE)]
def gift(k): return [P(rect(G, GH), ICE, stroke=None)] + [st(x, y, 4, WHITE) for x, y in ((8, 8), (28, 8), (8, 26), (28, 26))] + [box_(G / 2 - 3.5, 0, G / 2 + 3.5, GH, RED)]
def lid(): return [P(rect(G, G), ICE, stroke=None), box_(G / 2 - 3.5, 0, G / 2 + 3.5, G, RED), box_(0, G / 2 - 3.5, G, G / 2 + 3.5, RED)]

def tower(page, name, x, y, w, h, art, tab, tip=None, s=0):
    p = Part(page, name)
    for i in range(4):
        X = x + i * w; p.face(rect(w, h), art(i), place(X, y)); p.tab((X, y), (X + w, y), tab, tab + .3, tab + .3)
        if i: p.folds.append(((X, y), (X, y + h)))
        if tip:
            t, a = tip(i); p.face(t, a, place(X, y + h)); p.folds.append(((X, y + h), (X + w, y + h)))
            p.tab((X + w, y + h), (X + w / 2, y + h + s), 4, 4 / math.tan(min(1.4, 2 * math.atan(w / 2 / s))) + 1, 6)
    p.tab((x + 4 * w, y), (x + 4 * w, y + h), 7, 3, 3); return p

def pair(g, name, x, y, outline, art, a, b):
    p = Part(g, name); f = place(x, y); p.face(outline, art, f)
    p.tab(f(a, 0), f(b, 0), 7, 2, 2); g.note(x, y - 11, name.upper(), size=8, align="c")

def build():
    out = []
    g = Page("Body, antlers, tree and propeller"); out.append(g)
    p = Part(g, "Body"); x, y = 52, 101
    p.face(rect(L, W), top_art(), place(x, y)); p.face(SIDE, side_art(), place(x, y - H))
    p.face([(L - a, b) for a, b in SIDE], flip(side_art(), L), place(x + L, y + W + H, math.pi))
    p.face(rect(W, H), front_art(), place(x - H, y + W, -math.pi / 2)); p.face(rect(W, HT), back_art(), place(x + L + HT, y, math.pi / 2))
    b = y - H - W; e = x + F + SLP
    p.face(rect(F, W), bottom_art(), place(x, b)); p.face(rect(SLP, W), [P(rect(SLP, W), RED, stroke=None)], place(x + F, b))
    p.folds += [((x, y), (x + L, y)), ((x, y + W), (x + L, y + W)), ((x, y), (x, y + W)), ((x + L, y), (x + L, y + W)), ((x, y - H), (x + F, y - H)), ((x + F, b), (x + F, y - H))]
    p.tab((x, y + W), (x - H, y + W), 7, 7.5, 3); p.tab((x - H, y), (x, y), 7, 3, 7.5)
    p.tab((x + L + HT, y + W), (x + L, y + W), 6, 2, 6.5); p.tab((x + L, y), (x + L + HT, y), 6, 6.5, 2)
    p.tab((x, y - H), (x, b), 7, 7.5, 3); p.tab((x, b), (x + F, b), 7, 3, 3); p.tab((x + F, b), (e, b), 7, 3, 3)
    p.tab((e, b), (e, y - H), 6, 3, 3); p.tab((e, y - H), (x + F, y - H), 6, 3, 20)
    g.note(x + 47, y + W / 2 - 1, "SANTA", size=8, align="c"); g.note(x + 108, y + W / 2 - 1, "TAIL WING", size=8, align="c")
    g.note(x + WX - 17, b + W / 2 - 1, "WING", size=8, align="c")
    for k in range(2):
        pair(g, f"Antlers {k+1}", 225, 147 - 62 * k, ANT, antlers(), -11, 11); pair(g, f"Tree {k+1}", 267, 147 - 62 * k, TREE, tree(), -16, 16)
    p.cuts.append(((x + 7, y + W / 2 - 11.5), (x + 7, y + W / 2 + 11.5))); g.note(x + 10, y + W / 2, "slot", size=6, rot=90, align="c")
    mc.ringcut(p, place(x - H, y + W, -math.pi / 2), W / 2, NOSE_Z, 4.5)
    for k in (1, 2):
        q = Part(g, f"Propeller {k}"); u = 226 + 34 * (k - 1); q.face(PROP, prop(), place(u, 42)); g.note(u, 9.5, f"PROPELLER {k}", size=7, align="c")
    q = Part(g, "Red nose"); q.face(BALL, ball(), place(199, 62)); g.note(199, 50, "RED NOSE", size=7, align="c")
    q = Part(g, "Ring"); q.face(circle(0, 0, 10), [P(circle(0, 0, 10), WHITE, stroke=None), P(circle(0, 0, 4.2), None)], place(199, 34)); g.note(199, 20, "DISC", size=7, align="c")

    g = Page("Wings, Santa and the present"); out.append(g)
    for name, o, art, x, y, b, c in (("Wing", WING, wing(), 91, 148, 75, 34), ("Tail wing", TAIL, tail(), 232, 62, 36, 24)):
        w = Part(g, name); w.face(o, art, place(x, y)); w.face(o, art, place(x, y, math.pi)); w.folds.append(((x - b, y), (x + b, y)))
        if b == 36: w.cuts.append(((x - 16.5, y + 17), (x + 16.5, y + 17))); g.note(x, y + 12, "cut: slot for the tree", size=6, align="c", col=(1, 1, 1))
        g.note(x, y - c - 5, f"{name.upper()}: fold in the middle, glue both halves together.", size=8, align="c")
    tower(g, "Santa", 180, 126, SB, SH, santa, 7, hat, HAT); g.note(228, 112, "SANTA", size=8, align="c")
    p = tower(g, "Present", 16, 26, G, GH, gift, 7); x, y = 16 + G, 26 + GH
    p.face(rect(G, G), lid(), place(x, y)); p.folds.append(((x, y), (x + G, y)))
    p.tab((x + G, y), (x + G, y + G), 6, 3, 3); p.tab((x + G, y + G), (x, y + G), 6, 3, 3); p.tab((x, y + G), (x, y), 6, 3, 3)
    g.note(112, 70, "PRESENT: this is the stand.", size=8)
    mc.rolled(out, "Tube", 4)
    return out

def draw_model(pen, X, Y, S):
    s = Scene(pen, X - 34, Y - 6, .92, 58, INK); up, X1, Y1 = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    def ring(cx, z, w, h, art, tip=None, t=0):
        for k in (2, 1, 0, 3):
            q = math.pi + k * math.pi / 2; n, u = (round(math.cos(q)), round(math.sin(q))), (-round(math.sin(q)), round(math.cos(q)))
            o = (cx + n[0] * w / 2 - u[0] * w / 2, n[1] * w / 2 - u[1] * w / 2)
            s.face((*o, z), (*u, 0), up, rect(w, h), art(k))
            if tip:
                pts, ar = tip(k); s.face((*o, z + h), (*u, 0), (-n[0] * w / 2 / t, -n[1] * w / 2 / t, math.sqrt(t * t - w * w / 4) / t), pts, ar)
    c = WX - 17; ring(c, 0, G, GH, gift); s.face((c - G / 2, -G / 2, GH), X1, Y1, rect(G, G), lid())
    z, a, t = GH, W / 2, GH + H
    s.face((WX, 0, z), Y1, (-1, 0, 0), WING, wing())
    s.face((0, -a, z), X1, up, SIDE, side_art()); s.face((0, -a, t), X1, Y1, rect(L, W), top_art()); s.face((0, a, z), (0, -1, 0), up, rect(W, H), front_art())
    s.face((L, 0, t), Y1, (-1, 0, 0), TAIL, tail()); s.face((L - 17, 0, t), X1, up, TREE, tree())
    ring(47, t, SB, SH, santa, hat, HAT)
    s.face((7, 0, t), (0, -1, 0), up, ANT, antlers())
    q = math.radians(62); m = lambda art: [([(x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q)) for x, y in p], *r) for p, *r in art]
    s.face((-1, 0, z + NOSE_Z), (0, -1, 0), up, m([(PROP, 0)])[0][0], m(prop())); s.face((-2, 0, z + NOSE_Z), (0, -1, 0), up, BALL, ball())

if __name__ == "__main__":
    mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "christmas-plane", "Santa's Red-Nose Plane", RED
    mc.SUBTITLE, mc.SIZE_NOTE = "A Christmas plane for children to print, cut, fold and glue", "Finished size: about 12 cm long, 15 cm wide and 12 cm tall."
    mc.NEED = "a round pencil to roll the tube on"; mc.build, mc.draw_model = build, draw_model
    mc.STEPS = mc.STEPS[:3] + [
        ("Propeller:", "glue the two propellers back to back. Roll the tube round a pencil, glue it, and fold the flaps on one end open like a flower. Glue them on the propeller. Push the tube through the round hole in the face. Inside, fold the other flaps open and glue the disc on them, not on the face: now it turns!"),
        ("Antlers and tree:", "glue each pair back to back, but not the flaps. Push the flaps of the antlers through the slot in the body and glue them flat inside."),
        ("Body:", "fold it into a box and glue the flaps inside. Glue the red nose on the propeller."),
        ("Wings:", "fold both wings double and glue them. Cut the slot in the small one, push the tree through and glue its flaps flat underneath. Glue the wings on their marks, round corners to the face."),
        ("Santa and present:", "fold them into boxes. Close the hat one flap at a time. Glue Santa on his mark and the present under the big wing, as a stand."),
    ]
    mc.main()
