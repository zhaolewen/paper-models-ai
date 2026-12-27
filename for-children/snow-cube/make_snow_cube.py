# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Snowy Star Cube: a very easy original paper model on A4. Run: uv run make_snow_cube.py   Sizes in mm."""
import math, sys
from pathlib import Path
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from scene import *
from make_castle import star

S = 60                                             # side of the cube
NIGHT, BLUE, SKY, PINK, PURPLE, MINT = "#27407A", "#3F78B8", "#A9D6EE", "#F3B8C8", "#5B4A94", "#BFE3D3"
WHITE, GOLD, MOON, RED, GREEN, WOOD, SKIN, ORANGE, SHADE, INK = "#FFFFFF", "#F7C948", "#FFE79A", "#D9433B", "#2F8A5F", "#8E6244", "#F8D0B0", "#F08A3C", "#DCECF6", "#26315A"
SQ = [(0, 0), (S, 0), (S, S), (0, S)]

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, "w": .3, **k})
def bg(c): return [P(SQ, c, stroke=None)]
def st(x, y, r, c=GOLD): return star(x, y, r, fill=c, stroke=INK)
def dot(x, y, r, c=WHITE): return P(circle(x, y, r), c)
def dots(ps): return [dot(x, y, r) for x, y, r in ps]
def line(pts, w=.5): return P(pts, None, w=w, closed=False)
def inside(pts, fill):
    g = Polygon(pts).buffer(0).intersection(Polygon(SQ))
    return [P(list(q.exterior.coords)[:-1], fill) for q in getattr(g, "geoms", [g])]
def hill(cx, top, rx, ry, fill=WHITE):
    return inside([(cx + rx * math.cos(t * math.pi / 60), top - ry + ry * math.sin(t * math.pi / 60)) for t in range(61)], fill)
def flake(cx, cy, r, w, fill=WHITE):
    """a snowflake as one closed shape, so that it can be coloured in"""
    seg = []
    for k in range(6):
        t = math.pi / 2 + k * math.pi / 3
        pt = lambda d, a=0, e=0: (cx + d * math.cos(t) + e * math.cos(t + a), cy + d * math.sin(t) + e * math.sin(t + a))
        seg.append(LineString([(cx, cy), pt(r)]))
        for d, e in ((.42, .24), (.7, .24)):
            for a in (-1, 1): seg.append(LineString([pt(d * r), pt(d * r, a * math.pi / 3, e * r)]))
    g = unary_union([s.buffer(w / 2) for s in seg] + [Polygon(circle(cx, cy, w * 1.1))])
    assert g.geom_type == "Polygon" and not g.interiors
    return P(list(g.exterior.coords)[:-1], fill)

def snowflake():
    return bg(PURPLE) + [flake(30, 30, 24, 3.6), st(30, 30, 5.5)] + [st(x, y, 4) for x in (7.5, 52.5) for y in (7.5, 52.5)] \
        + dots([(5, 30, 1.6), (55, 30, 1.6), (18, 55, 1.3), (42, 55, 1.3), (18, 5, 1.3), (42, 5, 1.3)])
def snowman():
    a = bg(SKY) + hill(8, 15, 40, 20, SHADE) + hill(40, 11, 60, 18)
    a += [line([(20, 25), (10, 33)], .9), line([(13, 30.5), (9, 29)], .7), line([(40, 25), (50, 33)], .9), line([(47, 30.5), (51, 29)], .7)]
    a += [dot(30, 17, 12), dot(30, 35, 8.5)]
    a += [P([(22.5, 29.5), (37.5, 29.5), (38, 26.5), (22, 26.5)], RED), P([(33, 26.5), (37, 26.5), (38, 18), (34, 18)], RED)]
    a += [P([(20.5, 41.5), (39.5, 41.5), (39.5, 43.5), (20.5, 43.5)], NIGHT), P([(24, 43.5), (36, 43.5), (36, 53), (24, 53)], NIGHT), P([(24, 43.5), (36, 43.5), (36, 46), (24, 46)], RED)]
    a += [dot(27, 37.2, 1, INK), dot(33, 37.2, 1, INK), P([(30, 36), (30, 33.6), (37, 34.2)], ORANGE), dot(30, 21, 1.1, INK), dot(30, 15, 1.1, INK)]
    a.append(line([(30 + 4.5 * math.cos(t), 34.5 + 4 * math.sin(t)) for t in [math.pi * (1.2 + .06 * k) for k in range(11)]], .4))
    return a + [st(9, 50, 4.5), st(51, 49, 4.5)] + dots([(17, 42, 1.4), (5, 38, 1.2), (44, 40, 1.4), (55, 40, 1.2), (18, 56, 1.2), (42, 56.5, 1.2)])
def night():
    m = Polygon(circle(17, 41, 11.5, 60)).difference(Polygon(circle(22.5, 44.5, 9.5, 60)))
    a = bg(PURPLE) + [P(list(m.exterior.coords)[:-1], MOON)]
    dx, dy = math.cos(math.radians(155)), math.sin(math.radians(155))     # tail of the shooting star
    for off, l, c in ((3, 15, RED), (0, 18, WHITE), (-3, 15, SKY)):
        o = (46 - dy * off, 25 + dx * off); n = (-dy * 1.5, dx * 1.5)
        a.append(P([(o[0] + n[0], o[1] + n[1]), (o[0] + dx * l, o[1] + dy * l), (o[0] - n[0], o[1] - n[1])], c))
    a += [st(47, 25, 8.5)] + hill(14, 13, 34, 20, SHADE) + hill(48, 10, 34, 18)
    return a + [st(38, 52, 3.5), st(52, 46, 4), st(31, 42, 2.6), st(6, 55, 2.6), st(6, 24, 2.6)] + dots([(46, 55, 1.1), (30, 54, 1.1), (43, 41, 1.1), (55, 37, 1.1)])
def tree():
    a = bg(MINT) + hill(50, 14, 44, 20, SHADE) + hill(18, 11, 54, 18)
    a.append(P([(27, 7), (33, 7), (33, 14), (27, 14)], WOOD))
    for y, w, h in ((13, 19, 17), (24, 15, 15), (34, 11, 14)):
        a.append(P([(30 - w, y), (30 + w, y), (30, y + h)], GREEN))
        q = [(30 - w + 2 * w * k / 40, y - 1.8 * abs(math.sin(math.pi * k / 8))) for k in range(41)]
        a.append(P(q + [(30 + w - 2.4, y + 2.2), (30 - w + 2.4, y + 2.2)], WHITE))
    a += [dot(x, y, 1.8, c) for x, y, c in ((22, 18.5, RED), (30, 19.5, GOLD), (38, 18.5, RED), (25.5, 29, GOLD), (34.5, 29, RED), (30, 39.5, RED))]
    return a + [st(30, 48.5, 6), flake(9.5, 45, 6, .9), flake(50.5, 45, 6, .9)] + dots([(9, 31, 1.3), (17, 37, 1.3), (51, 31, 1.3), (43, 37, 1.3), (19, 54, 1.3), (41, 54, 1.3)])
def happy_star():
    a = bg(NIGHT) + [st(30, 29, 25), dot(25.5, 31, 1.7, INK), dot(34.5, 31, 1.7, INK), dot(21.8, 27, 1.7, PINK), dot(38.2, 27, 1.7, PINK)]
    a.append(line([(30 + 3.6 * math.cos(t), 27.5 + 3.4 * math.sin(t)) for t in [math.pi * (1 + .1 * k) for k in range(11)]], .6))
    return a + [flake(9, 51, 6, .9), flake(51, 51, 6, .9), flake(30, 8, 6, .9)] + dots([(6, 23, 1.5), (54, 23, 1.5), (6, 7, 1.5), (54, 7, 1.5), (18, 45, 1.2), (42, 45, 1.2)])
def blob(cs, fill):
    """several circles joined into one fluffy shape"""
    return P(list(unary_union([Polygon(circle(*c)) for c in cs]).exterior.coords)[:-1], fill)
def soft(pts):
    """round off the corners of a line"""
    for _ in range(4):
        q = [pts[0]]
        for (a, b), (c, d) in zip(pts, pts[1:]): q += [(.75 * a + .25 * c, .75 * b + .25 * d), (.25 * a + .75 * c, .25 * b + .75 * d)]
        pts = q + [pts[-1]]
    return pts
def santa():
    a = bg(BLUE) + inside(soft([(4, -1), (6, 7), (14, 12), (46, 12), (54, 7), (56, -1)]), RED)
    a.append(blob([(30, 19, 13)] + [(30 + 14.5 * math.cos(t), 21 + 13 * math.sin(t), 4.2) for t in [math.pi * (1 + k / 8) for k in range(9)]] + [(15.5, 26, 3.6), (44.5, 26, 3.6)], WHITE))
    a.append(P([(17.5, 36)] + [(30 + 12.5 * math.cos(t), 27 + 9 * math.sin(t)) for t in [math.pi * (1 + k / 24) for k in range(25)]] + [(42.5, 36)], SKIN))
    hat = [(16, 36), (17, 44), (21, 51), (28, 55.5), (36, 56), (43, 53), (48.5, 47), (51, 40), (47, 39), (44, 43), (43.5, 36)]
    a += [P(soft(hat), RED), line(soft([(44.5, 41.6), (43.4, 44.5), (40.5, 47.5)]), .3), dot(49, 37, 4.2)]
    a.append(blob([(16 + 4 * k, 36.5, 3.4) for k in range(8)], WHITE))
    a += [dot(25, 29.5, 1.4, INK), dot(35, 29.5, 1.4, INK), dot(21.3, 25.5, 2, PINK), dot(38.7, 25.5, 2, PINK)]
    a.append(P([(30 + 4 * math.cos(t), 18.5 + 4 * math.sin(t)) for t in [math.pi * (1 + k / 12) for k in range(13)]], RED))
    a += [blob([(s * x + 30, y, q) for s in (-1, 1) for x, y, q in ((2.4, 21.6, 2.6), (5.6, 21.2, 2.2), (8.4, 22, 1.6))], WHITE), dot(30, 25.2, 2.5, "#EE8F7C")]
    return a + [flake(8, 50, 6, .9), st(54, 54, 3.6), st(6.5, 34, 3.2), st(54.5, 25, 3.2)] + dots([(17, 55, 1.3), (6.5, 20, 1.3), (54, 15, 1.3), (56, 45.5, 1.2), (9, 41, 1.1)])
SIDES = [santa, snowman, night, tree]

def build():
    g = Page("Cube"); p = Part(g, "Cube"); x, y, T = 24, 72, 8
    for i, art in enumerate(SIDES):
        X = x + i * S; p.face(SQ, art(), place(X, y))
        if i: p.folds.append(((X, y), (X, y + S)))
        if i != 1:
            p.tab((X, y), (X + S, y), T, T + 1, T + 1); p.tab((X + S, y + S), (X, y + S), T, T + 1, T + 1)
    X = x + S; p.face(SQ, happy_star(), place(X, y + S)); p.face(SQ, snowflake(), place(X, y - S))
    p.folds += [((X, y + S), (X + S, y + S)), ((X, y), (X + S, y))]
    p.tab((x + 4 * S, y), (x + 4 * S, y + S), T, 4, 4)
    g.note(X + S + 6, y + S + 32, "TOP", size=8); g.note(X + S + 6, y - 32, "BOTTOM", size=8)
    return [g]

def draw_model(pen, X, Y, _):
    for ox, oy, turn in ((-37, 34, 0), (37, -22, 180)):       # the same cube from the front and from behind
        s = Scene(pen, X + ox, Y + oy, .92, turn, INK); a = S / 2
        for k, art in enumerate(SIDES):
            q = -math.pi / 2 + k * math.pi / 2; n = (round(math.cos(q)), round(math.sin(q))); u = (-n[1], n[0])
            s.face((n[0] * a - u[0] * a, n[1] * a - u[1] * a, 0), (*u, 0), (0, 0, 1), SQ, art())
        s.face((a, -a, S), (0, 1, 0), (-1, 0, 0), SQ, happy_star())
    pen.text(X - 37, Y + 13, "front", 9, align="c"); pen.text(X + 37, Y - 43, "back", 9, align="c")

if __name__ == "__main__":
    mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "snow-cube", "Snowy Star Cube", BLUE
    mc.SUBTITLE, mc.SIZE_NOTE = "A winter cube for children to print, cut, fold and glue", "Finished size: 6 x 6 x 6 cm."
    mc.NEED = ""; mc.build, mc.draw_model = build, draw_model
    mc.STEPS = mc.STEPS[:1] + [
        ("Colour", "the black and white page before you cut anything."),
        ("Cut", "around the outside line. It is all one piece! Do not cut off the grey flaps."),
        ("Fold", "back along every dashed line, then open it again. Run a ruler along the lines for neat edges."),
        ("Side:", "put glue on the long flap at the end and stick it inside the Santa side. Now you have a square tube."),
        ("Bottom:", "fold the three bottom flaps in, put glue on them and press the bottom down."),
        ("Top:", "do the same with the happy star. Hold it until the glue is dry."),
        ("Idea:", "make several cubes and stack them into a snowy tower, or hide a tiny surprise inside before you close the top."),
    ]
    mc.main()
