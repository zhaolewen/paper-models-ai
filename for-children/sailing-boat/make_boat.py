# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Sunny Gull: an original paper sailing boat on A4. Run: uv run make_boat.py   Sizes in mm.
Model axes: bow towards -x, z up. The sides lean outwards, the deck is wider than the bottom."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from scene import *

RED, WHITE, NAVY, WOOD, WOOD2, SUN, AQUA, SKY, INK = "#D64B3F", "#FFFFFF", "#24476B", "#E3BC85", "#B98850", "#F9C23C", "#53B7B0", "#CFEBF2", "#3A3F55"
BOTTOM = [(-70, 0), (-10, -22), (70, -22), (70, 22), (-10, 22)]
H, FLARE = 24, 6
MAST_X, FOOT = -14, 20                            # mast place, sail height above the deck
MAST = 5                                          # square paper mast
SAIL = [(-50, 0), (72, 0), (3, 128), (-3, 128), (-5, 100)]
CX, CL, CW, CH = 0, 40, 26, 13                    # cabin: front x, length, width, height

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, **k})
def box_(x0, y0, x1, y1, fill, **k): return P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, **k)

def grow(pts, d):
    n, out = len(pts), []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        l = lambda p, q: (lambda dx, dy, L: (dy / L, -dx / L, (dy * p[0] - dx * p[1]) / L + d))(q[0] - p[0], q[1] - p[1], math.dist(p, q))
        a1, b1, c1 = l(a, b); a2, b2, c2 = l(b, c); D = a1 * b2 - a2 * b1
        out.append(((c1 * b2 - c2 * b1) / D, (a1 * c2 - a2 * c1) / D))
    return out
DECK = grow(BOTTOM, FLARE)

def side(i):
    """hull side i: outline in its own plane + 3D frame"""
    j = (i + 1) % 5; p, q = (*BOTTOM[i], 0), (*BOTTOM[j], 0); u = norm(sub(q, p))
    t0, t1 = (*DECK[i], H), (*DECK[j], H)
    x = lambda t: sum(a * b for a, b in zip(sub(t, p), u))
    r = tuple(a - x(t0) * b for a, b in zip(sub(t0, p), u)); s = math.hypot(*r)
    return [(0, 0), (math.dist(p, q), 0), (x(t1), s), (x(t0), s)], p, u, norm(r)

def side_art(i):
    o = side(i)[0]; mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    band = lambda a, b, c: P([mix(o[0], o[3], a), mix(o[1], o[2], a), mix(o[1], o[2], b), mix(o[0], o[3], b)], c)
    a = [P(o, RED, stroke=None), band(0, .3, NAVY), band(.3, .4, WHITE), band(.86, 1, WOOD)]
    L, y = o[1][0], .63 * o[2][1]
    if i == 2: return a + [P([(L/2 + 5*x, y + 4.6*k) for x, k in ((-1.8, .9), (-.7, .2), (0, .6), (.7, .2), (1.8, .9), (.5, -.5), (0, -.1), (-.5, -.5))], WHITE)]
    for x in ((14, 32, 50, 68) if i in (1, 3) else (L * (.72 if i == 0 else .28),)):
        x = x if i != 3 else L - x
        a += [P(circle(x, y, 4), SUN), P(circle(x, y, 2.7), SKY)]
    return a

def planks(pts, y0, y1):
    from shapely.geometry import LineString, Polygon
    a, y = [], y0
    while y <= y1:
        g = LineString([(-200, y), (200, y)]).intersection(Polygon(pts))
        if not g.is_empty and g.length > 2: a.append(P(list(g.coords), None, stroke=WOOD2, closed=False))
        y += 5.6
    return a

def deck_art():
    a = [P(DECK, WOOD, stroke=None)] + planks(DECK, -22.4, 23) + [P(grow(DECK, -2.5), None, stroke=WOOD2, w=.4)]
    a.append(box_(CX, -CW / 2, CX + CL, CW / 2, WHITE)); a.append(box_(52, -14, 66, 14, WOOD2))
    return a + [box_(MAST_X - 5, -5, MAST_X + 5, 5, WHITE)]
def bottom_art(): return [P(BOTTOM, NAVY, stroke=None), P([(-50, 0), (-8, -5), (60, -5), (60, 5), (-8, 5)], RED), box_(MAST_X - MAST / 2 - 5, -MAST / 2, MAST_X + MAST / 2 + 5, MAST / 2, WHITE), box_(MAST_X - MAST / 2, -MAST / 2 - 5, MAST_X + MAST / 2, MAST / 2 + 5, WHITE)]

def cab_side(L, long):
    a = [box_(0, 0, L, CH, WHITE, stroke=None), box_(0, CH - 2.5, L, CH, AQUA)]
    if long:
        for x in (10, 20, 30): a += [box_(x - 3.6, 3, x + 3.6, 8.8, SUN), box_(x - 2.5, 4, x + 2.5, 7.8, SKY)]
    else: a += [box_(L / 2 - 4, 0, L / 2 + 4, 9.2, WOOD2), P(circle(L / 2 + 2.4, 4.5, .7), SUN)]
    return a
ROOF = [(0, 0), (CL, 0), (CL, CW), (0, CW)]
def roof(): return [P(ROOF, AQUA, stroke=None), box_(6, 6, 18, CW - 6, SKY), box_(24, 9, 34, CW - 9, WHITE)]

def sail_art():
    e = lambda y: 72 - 69 * y / 128
    a = [P(SAIL, WHITE, stroke=None)]
    for y0, y1, c in ((8, 20, AQUA), (26, 32, SUN), (92, 104, RED)): a.append(P([(3, y0), (e(y0), y0), (e(y1), y1), (3, y1)], c))
    a.append(P(circle(19, 58, 9), SUN))
    for k in range(12):
        t = 2 * math.pi * k / 12; r = lambda d, w: (19 + d * math.cos(t + w), 58 + d * math.sin(t + w))
        a.append(P([r(10.5, -.14), r(13.8, 0), r(10.5, .14)], RED))
    f = lambda y: -50 + 45 * y / 100
    a.append(P([(-50, 0), (-3, 0), (-3, 128), (-5, 100)], SKY))
    for y0, y1, c in ((8, 20, RED), (26, 32, WHITE)): a.append(P([(f(y0), y0), (-3, y0), (-3, y1), (f(y1), y1)], c))
    return a + [box_(-3, 0, 3, 128, WOOD)]

def unfold(ids, turn):
    maps, o, ang = [], (0, 0), math.radians(turn)
    for n, i in enumerate(ids):
        out = side(i)[0]
        if n:
            e, l = sub(prev_f(*prev[2]), prev_f(*prev[1])), out[3]
            ang = math.atan2(e[1], e[0]) - math.atan2(l[1], l[0]); o = prev_f(*prev[1])
        f = place(*o, ang); maps.append((i, out, f)); prev, prev_f = out, f
    return maps

def chain(page, name, ids, x, y):
    """unfold hull sides next to each other, turned as flat as possible; box corner goes to (x, y)"""
    high = lambda m: (lambda ys: max(ys) - min(ys))([f(*p)[1] for _, out, f in m for p in out])
    maps = min((unfold(ids, t) for t in range(-60, 61)), key=high)
    pts = [f(*p) for _, out, f in maps for p in out]; dx, dy = x - min(p[0] for p in pts), y - min(p[1] for p in pts)
    p = Part(page, name); ins = {0: 21, 1: 2.5, 2: 7.5, 3: 7.5, 4: 2.5}          # by corner: sharp bow, side, stern
    for n, (i, out, f) in enumerate(maps):
        g = lambda a, b, f=f: (f(a, b)[0] + dx, f(a, b)[1] + dy); a, b = ins[i], ins[(i + 1) % 5]
        p.face(out, side_art(i), g); q = [g(*c) for c in out]
        p.tab(q[0], q[1], 7, a, b); p.tab(q[2], q[3], 7, b, a)
        if n: p.folds.append((q[0], q[3]))
    p.tab(q[1], q[2], 7, 3, 3); return p

def hole(p, f):
    q = MAST / 2 + .3; c = [f(MAST_X + a * q, b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; p.cuts += list(zip(c, c[1:]))

def build():
    out = []
    g = Page("Hull"); out.append(g)
    chain(g, "Side A", (0, 1, 2), 20, 135); g.note(20, 191, "HULL SIDE A (with the stern)", size=8)
    chain(g, "Side B", (3, 4), 20, 82); g.note(20, 125, "HULL SIDE B", size=8)
    b = Part(g, "Bottom"); b.face(BOTTOM, bottom_art(), place(92, 38)); hole(b, place(92, 38)); g.note(170, 37, "BOTTOM of the hull", size=8)

    g = Page("Deck, cabin and lifebuoys"); out.append(g)
    d = Part(g, "Deck"); d.face(DECK, deck_art(), place(110, 160)); f = place(110, 160); hole(d, f)
    g.note(*f(CX + CL / 2, -1), "CABIN", size=7, align="c"); g.note(*f(MAST_X, 7), "mast", size=7, align="c"); g.note(22, 192, "DECK", size=8)
    c = Part(g, "Cabin"); x, y = 60, 60; c.face(ROOF, roof(), place(x, y))
    for k, (L, D) in enumerate(((CL, CW), (CW, CL)) * 2):
        q = place(x + CL / 2, y + CW / 2, k * math.pi / 2); m = lambda a, b, q=q, L=L, D=D: q(a - L / 2, b - D / 2 - CH)
        c.face([(0, 0), (L, 0), (L, CH), (0, CH)], cab_side(L, k % 2 == 0), m); c.folds.append((m(0, CH), m(L, CH)))
        c.tab(m(0, 0), m(L, 0), 6, 6.5, 6.5)
        if k % 2 == 0: c.tab(m(L, 0), m(L, CH), 6, 1.5, 1.5); c.tab(m(0, CH), m(0, 0), 6, 1.5, 1.5)
    g.note(x + CL / 2, y - 29, "CABIN: fold everything down, glue the corners.", size=8, align="c")
    for k in range(4):
        x, y = 160 + 28 * k, 75; r = Part(g, f"Buoy {k+1}"); ring = circle(x, y, 9)
        art = [P(ring, WHITE, stroke=None)]
        for j in range(4):
            t = [math.pi / 2 * j + w for w in (.35, .6, .85, 1.1)]
            art.append(P([(x + 9 * math.cos(w), y + 9 * math.sin(w)) for w in t] + [(x + 4.5 * math.cos(w), y + 4.5 * math.sin(w)) for w in t[::-1]], RED))
        r.face(ring, art + [P(circle(x, y, 4.5), SKY)], lambda a, b: (a, b))
    g.note(202, 58, "LIFEBUOYS x 4: glue them where you like.", size=8, align="c")

    g = Page("Sails, mast and flag"); out.append(g)
    for k, (cx, s) in enumerate(((68, 1), (229, -1))):
        p = Part(g, f"Sail {k+1}"); p.face(SAIL, sail_art(), lambda a, b, cx=cx, s=s: (cx + s * a, 64 + b))
        g.note(cx, 57, f"SAIL {'left' if k == 0 else 'right'} side", size=8, align="c")
    p = Part(g, "Flag"); x, y = 246, 27
    for s in (-1, 1):
        o = [(0, -7), (s * 24, 0), (0, 7)]; p.face(o, [P(o, RED, stroke=None), P(circle(s * 7, 0, 2.6), SUN)], place(x, y))
    p.folds.append(((x, y - 7), (x, y + 7)))
    g.note(246, 13, "FLAG: fold it around the top of the mast and glue.", size=8, align="c")
    m = Part(g, "Mast"); x, y, n = 20, 14, H + FOOT + 146
    for i in range(4):
        m.face([(0, 0), (n, 0), (n, MAST), (0, MAST)], [box_(0, 0, n, MAST, WOOD2, stroke=None)], place(x, y + i * MAST))
        if i: m.folds.append(((x, y + i * MAST), (x + n, y + i * MAST)))
        m.tab((x, y + (i + 1) * MAST), (x, y + i * MAST), 5, .4, .4)
    m.tab((x + n, y + 4 * MAST), (x, y + 4 * MAST), 4.5, 1, 1); g.note(14, 42, "MAST: fold it into a long square tube and glue it. The four small flaps are the foot.", size=8)
    return out

def draw_model(pen, X, Y, S):
    s = Scene(pen, X + 2, Y - 22, .84, 52, INK); up = (0, 0, 1)
    for i in range(5):
        o, p, u, v = side(i); s.face(p, u, v, o, side_art(i))
    s.face((0, 0, H), (1, 0, 0), (0, 1, 0), DECK, deck_art())
    a, b = CX + CL, CW / 2
    for o, u, L, lg in (((CX, -b), (1, 0, 0), CL, 1), ((a, -b), (0, 1, 0), CW, 0), ((a, b), (-1, 0, 0), CL, 1), ((CX, b), (0, -1, 0), CW, 0)):
        s.face((*o, H), u, up, [(0, 0), (L, 0), (L, CH), (0, CH)], cab_side(L, lg))
    s.face((CX, -b, H + CH), (1, 0, 0), (0, 1, 0), ROOF, roof())
    z = H + FOOT; s.line((MAST_X, 0, H), (MAST_X, 0, z + 146), WOOD2, MAST * .84)
    s.face((MAST_X, 0, z), (1, 0, 0), up, SAIL, sail_art())
    o = [(0, 131), (24, 138), (0, 145)]; s.face((MAST_X, 0, z), (1, 0, 0), up, o, [P(o, RED), P(circle(7, 138, 2.6), SUN)])

if __name__ == "__main__":
    mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "sailing-boat", "Sunny Gull", NAVY
    mc.SUBTITLE, mc.SIZE_NOTE = "A sailing boat to print, cut, fold and glue", "Finished size: about 16 cm long and 19 cm tall. For the shelf, not for water."
    mc.NEED = ""; mc.build, mc.draw_model = build, draw_model
    mc.STEPS = mc.STEPS[:3] + [
        ("Hull:", "glue side A and side B together at the stern and at the pointed bow. Fold all the other flaps in."),
        ("Bottom and deck:", "first an adult cuts out the two square holes. Glue the bottom on the lower flaps and the deck on the upper flaps."),
        ("Cabin:", "fold it into a box and glue it on its white mark, behind the mast."),
        ("Mast:", "fold and glue the long tube. Push it up from below, through both holes. Glue its four small flaps under the boat, on the white cross."),
        ("Sails:", "glue the brown strip of each sail on the mast, one sail on each side, 2 cm above the deck. Glue the edges of the sails together."),
        ("Finish:", "fold the flag around the top of the mast. Glue the lifebuoys where you like."),
    ]
    mc.main()
