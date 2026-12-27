# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Frostberry Castle: an original paper model on A4. Run: uv run make_castle.py
All sizes are millimetres. The same face artwork is used for the flat nets and
for the 3D picture, so the picture shows what the glued model looks like."""
import math, random, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2]))
from versions import cover_line
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from shapely.geometry import MultiPoint, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
TITLE = "Frostberry Castle"
SUBTITLE = "A winter castle to print, cut, fold and glue"
SIZE_NOTE = "Finished size: about 18 x 18 cm, 18 cm tall plus the flag."
FILE = "castle"
# ---- sizes -------------------------------------------------------------
HALL, HALL_H = 64, 60
LID, SKIRT = 68, 8
KEEP, KEEP_H = 16, 60            # octagon side, height
KROOF, KROOF_S = 18, 64          # octagon roof side, slant height
TOW, TOW_H = 26, 70
TROOF, TROOF_S = 30, 50
POS = 72                         # corner tower centre distance
WALL, WALL_H, BATT = 2 * (POS - TOW / 2), 26, 5
PLATE, RIM = 174, 8                 # base, and its folded edge
TREE_R, TREE_A, TREE_N = 30, 130, 12
# ---- colours -----------------------------------------------------------
STONE, STONE2, SNOW = "#F3E9E4", "#DCCBC8", "#FFFFFF"
BERRY, BERRY2, GOLD = "#A8325E", "#7C2147", "#E9B44C"
NIGHT, WOOD, PINE, PINE2 = "#3D3A66", "#8A5A3C", "#3F7D62", "#2C5B47"
ACCENT = BERRY
GROUND, PATH, INK = "#EAF1F3", "#D9CDBF", "#4A3B47"


def rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


# ---- artwork: lists of (points, fill, stroke, width, closed) -------------
def poly(pts, fill=None, stroke=INK, w=.2, closed=True):
    return (pts, fill, stroke, w, closed)

def rect(x, y, wide, high, **k):
    return poly([(x, y), (x + wide, y), (x + wide, y + high), (x, y + high)], **k)

def arch(cx, y, w, h, **k):
    r, n = w / 2, 40
    top = [(cx + r * math.cos(math.pi * i / n), y + h - r * 1.25 + 1.25 * r * math.sin(math.pi * i / n) ** .85)
           for i in range(n + 1)]
    return poly([(cx - r, y), (cx + r, y)] + top, **k)

def star(cx, cy, r, **k):
    return poly([(cx + (r if i % 2 == 0 else r * .42) * math.sin(math.pi * i / 5),
                  cy + (r if i % 2 == 0 else r * .42) * math.cos(math.pi * i / 5)) for i in range(10)], **k)

def wave(x0, x1, y, amp, n, m=8):
    N = n * m
    return [(x0 + (x1 - x0) * i / N, y - amp * abs(math.sin(math.pi * i / m))) for i in range(N + 1)]

def window(cx, y, w, h):
    a = [arch(cx, y, w, h, fill=GOLD), arch(cx, y + .9, w - 2, h - 2.1, fill=NIGHT)]
    a += [poly([(cx, y + .9), (cx, y + h - 1.2)], stroke=GOLD, w=.4, closed=False),
          poly([(cx - w / 2 + 1, y + h * .45), (cx + w / 2 - 1, y + h * .45)], stroke=GOLD, w=.4, closed=False)]
    return a + [rect(cx - w / 2 - 1, y - 1.6, w + 2, 1.8, fill=SNOW)]

def door(cx, w, h):
    a = [arch(cx, 0, w + 4, h + 3, fill=GOLD), arch(cx, 0, w, h, fill=WOOD),
         poly([(cx, 0), (cx, h)], w=.3, closed=False)]
    for s in (-1, 1):
        a.append(poly([(cx + s * w / 4, 0), (cx + s * w / 4, h * .8)], closed=False))
        a.append(star(cx + s * w / 4, h * .5, w * .13, fill=GOLD))
    return a

def stone(w, h, seed, drift=True, trim=True):
    rnd = random.Random(seed)
    a = [rect(0, 0, w, h, fill=STONE, stroke=None)]
    y = 9
    while y < h - 8:
        k = max(1, round(w / 22))        # one brick per slot, so bricks never overlap
        for j in range(k):
            x = rnd.uniform(j * w / k + 1.5, (j + 1) * w / k - 8)
            a.append(rect(x, y, 6.5, 3, fill=STONE2))
        y += 8
    if trim:
        a.append(rect(0, h - 3, w, 3, fill=GOLD))
    if drift:
        a.append(poly([(0, 0), (w, 0)] + wave(w, 0, 4.5, 1.8, max(2, round(w / 9))), fill=SNOW))
    return a

def hall_face(i):
    a = stone(HALL, HALL_H, i + 10)
    if i == 0:
        a += door(32, 17, 27) + [star(32, 39, 5, fill=GOLD)]
        a += window(12, 22, 9, 18) + window(52, 22, 9, 18)
    else:
        for x in (13, 32, 51):
            a += window(x, 20, 10, 22)
    return a

def keep_face(i):
    a = stone(KEEP, KEEP_H, i + 30)
    return a + (window(8, 28, 8.5, 20) if i % 2 == 0 else [star(8, 40, 4, fill=GOLD), star(8, 20, 2.6, fill=GOLD)])

def tower_face(i):
    a = stone(TOW, TOW_H, i + 50)
    return a + window(13, 42, 9, 17) + [star(13, 36, 2.6, fill=GOLD)]

def wall_outline():
    pts, x = [(0, 0), (WALL, 0)], WALL
    n = 11                       # merlon, gap, merlon ... starts and ends with a merlon
    d = WALL / n
    for i in range(n):
        y = WALL_H + (BATT if i % 2 == 0 else 0)
        pts += [(WALL - i * d, y), (WALL - (i + 1) * d, y)]
    return pts

def wall_face(front):
    o = wall_outline()
    a = [poly(o, fill=STONE, stroke=None)] + stone(WALL, WALL_H, 70 + front, trim=False)[1:]
    a.append(rect(0, WALL_H - 3, WALL, 2, fill=GOLD))
    d = WALL / 11
    for i in range(0, 11, 2):
        a.append(rect(i * d, WALL_H + BATT - 2, d, 2, fill=SNOW))
    if front:
        a += door(WALL / 2, 18, 19)
    for x in ((18, 36, 82, 100) if front else (18, 38.7, 59, 79.3, 100)):
        a.append(poly([(x - 5, 21), (x + 5, 21), (x + 5, 11), (x, 7), (x - 5, 11)], fill=BERRY))
        a.append(star(x, 15.5, 3.3, fill=GOLD))
    return a

def tri(b, s):
    return [(0, 0), (b, 0), (b / 2, s)]

def roof_face(b, s, n):
    a = [poly(tri(b, s), fill=BERRY, stroke=None)]
    y = 5
    while y < s * .6:
        hw = b / 2 * (1 - y / s)
        a.append(poly(wave(b / 2 - hw, b / 2 + hw, y, 1.8, n), stroke=BERRY2, w=.35, closed=False))
        y += 5.5
    hw = b / 2 * .34
    a.append(poly([(b / 2, s)] + wave(b / 2 - hw, b / 2 + hw, s * .66, 3, 2), fill=SNOW))
    a.append(rect(0, 0, b, 1.3, fill=GOLD, stroke=None))
    # keep the gold edge inside the triangle
    k = b / 2 * 1.3 / s
    a[-1] = poly([(0, 0), (b, 0), (b - k, 1.3), (k, 1.3)], fill=GOLD)
    return a

TB = 2 * TREE_R * math.sin(math.radians(TREE_A / TREE_N / 2))
TS = TREE_R * math.cos(math.radians(TREE_A / TREE_N / 2))
def tree_face():
    a = [poly(tri(TB, TS), fill=PINE, stroke=None)]
    for f in (.12, .36, .6):
        def hw(t): return TB / 2 * (1 - t)
        g = f + .09
        lo = wave(TB / 2 - hw(f), TB / 2 + hw(f), TS * f, 1.6, 1)
        a.append(poly(lo + [(TB / 2 + hw(g), TS * g), (TB / 2 - hw(g), TS * g)], fill=SNOW, stroke=None))
        a.append(poly(lo, stroke=PINE2, w=.3, closed=False))
    f = .84
    a.append(poly([(TB / 2 - TB / 2 * (1 - f), TS * f), (TB / 2 + TB / 2 * (1 - f), TS * f), (TB / 2, TS)], fill=SNOW, stroke=None))
    a.append(poly([(TB / 2 - TB / 2 * (1 - f), TS * f), (TB / 2 + TB / 2 * (1 - f), TS * f)], stroke=PINE2, closed=False))
    return a

def skirt_outline():
    n, pts = 12, [(LID, SKIRT), (0, SKIRT)]
    d = LID / n
    pts.append((0, 5))
    for i in range(n):
        pts += [((i + .5) * d, 0 if i % 2 == 0 else 2), ((i + 1) * d, 5)]
    return pts

def skirt_face():
    return [poly(skirt_outline(), fill=SNOW, stroke=None), rect(0, SKIRT - 2, LID, 2, fill=GOLD)]

def ngon(n, side, cx=0, cy=0):
    R = side / 2 / math.sin(math.pi / n)
    return [(cx + R * math.cos(-math.pi / 2 - math.pi / n + 2 * math.pi * i / n),
             cy + R * math.sin(-math.pi / 2 - math.pi / n + 2 * math.pi * i / n)) for i in range(n)]

def lid_face():
    a = [rect(0, 0, LID, LID, fill=GROUND, stroke=None)]
    for x in (8, LID - 8):
        for y in (8, LID - 8):
            a.append(star(x, y, 4, fill=GOLD))
    return a + [poly(ngon(8, KEEP, LID / 2, LID / 2), fill=SNOW, w=.3)]

def plate_face():
    c, a = PLATE / 2, [rect(0, 0, PLATE, PLATE, fill=GROUND, stroke=None)]
    a.append(rect(c - 9, 0, 18, c - HALL / 2, fill=PATH))
    y = 6
    while y < c - HALL / 2 - 3:
        a.append(poly([(c - 9, y), (c + 9, y)], closed=False)); y += 6
    for x, y, r in ((40, 45, 4), (138, 45, 4), (40, 133, 4), (138, 133, 4), (40, 89, 3), (138, 89, 3), (89, 137, 3)):
        a.append(star(x, y, r, fill=SNOW))
    a.append(rect(c - HALL / 2, c - HALL / 2, HALL, HALL, fill=SNOW, w=.3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.append(rect(c + sx * POS - TOW / 2, c + sy * POS - TOW / 2, TOW, TOW, fill=SNOW, w=.3))
    i, o = c - POS + TOW / 2, c + POS - TOW / 2
    for s in (c - POS, c + POS):
        a.append(poly([(i, s), (o, s)], stroke=BERRY, w=.5, closed=False))
        a.append(poly([(s, i), (s, o)], stroke=BERRY, w=.5, closed=False))
    return a


# ---- drawing --------------------------------------------------------------
class Pen:
    def __init__(self, c, colour):
        self.c, self.colour = c, colour

    def art(self, items, f, shade=1.0):
        c = self.c
        for pts, fill, stroke, w, closed in items:
            p = c.beginPath()
            q = [f(*t) for t in pts]
            p.moveTo(q[0][0] * mm, q[0][1] * mm)
            for x, y in q[1:]:
                p.lineTo(x * mm, y * mm)
            if closed: p.close()
            if fill:
                c.setFillColorRGB(*([v * shade for v in rgb(fill)] if self.colour else (1, 1, 1)))
            if stroke:
                c.setStrokeColorRGB(*(rgb(stroke) if self.colour else (.35, .35, .35)))
                c.setLineWidth(w * mm)
            c.drawPath(p, stroke=int(bool(stroke)), fill=int(bool(fill)))

    def text(self, x, y, s, size=8, font="Helvetica", col=(.2, .2, .2), align="l", rot=0):
        c = self.c
        c.saveState(); c.translate(x * mm, y * mm); c.rotate(rot)
        c.setFillColorRGB(*col); c.setFont(font, size)
        {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](0, 0, s)
        c.restoreState()

    def line(self, p, q, w=.2, dash=None, col=(0, 0, 0)):
        c = self.c
        c.saveState(); c.setStrokeColorRGB(*col); c.setLineWidth(w * mm)
        if dash: c.setDash([d * mm for d in dash])
        c.line(p[0] * mm, p[1] * mm, q[0] * mm, q[1] * mm); c.restoreState()


def place(ox, oy, ang=0, px=0, py=0):
    """local point -> page: rotate about local pivot (px,py), put the pivot at (ox,oy)"""
    ca, sa = math.cos(ang), math.sin(ang)
    return lambda x, y: (ox + (x - px) * ca - (y - py) * sa, oy + (x - px) * sa + (y - py) * ca)


class Part:
    def __init__(self, page, name):
        self.page, self.name = page, name
        self.faces, self.tabs, self.folds, self.cuts, self.valleys = [], [], [], [], []
        page.parts.append(self)

    def face(self, outline, art, f):
        self.faces.append(([f(*p) for p in outline], art, f))

    def tab(self, p, q, h, i1, i2):
        """glue flap on the right-hand side of p->q"""
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = uy, -ux
        self.tabs.append([p, q, (q[0] - ux * i2 + nx * h, q[1] - uy * i2 + ny * h),
                          (p[0] + ux * i1 + nx * h, p[1] + uy * i1 + ny * h)])
        self.folds.append((p, q))

    def outline(self):
        u = unary_union([Polygon(f[0]).buffer(.01, join_style=2) for f in self.faces] +
                        [Polygon(t).buffer(.01, join_style=2) for t in self.tabs])
        assert u.geom_type == "Polygon", self.name
        return u

    def draw(self, pen):
        c = pen.c
        for t in self.tabs:
            p = c.beginPath(); p.moveTo(t[0][0] * mm, t[0][1] * mm)
            for x, y in t[1:]: p.lineTo(x * mm, y * mm)
            p.close(); c.setFillGray(.93); c.drawPath(p, stroke=0, fill=1)
            x, y = (sum(v[k] for v in t) / 4 for k in (0, 1))
            ang = math.degrees(math.atan2(t[1][1] - t[0][1], t[1][0] - t[0][0]))
            if ang > 90.1 or ang <= -90: ang += 180
            if math.dist(t[2], t[3]) > 9:
                r = math.radians(ang)
                pen.text(x + .8 * math.sin(r), y - .8 * math.cos(r), "glue", 6, col=(.5, .5, .5), align="c", rot=ang)
        for _, art, f in self.faces:
            pen.art(art, f)
        for p, q in self.folds:
            pen.line(p, q, .5, col=(1, 1, 1)); pen.line(p, q, .25, (1.6, 1.1), (.1, .1, .1))
        for p, q in self.valleys:       # dotted: fold forward
            pen.line(p, q, .7, col=(1, 1, 1)); pen.line(p, q, .5, (.5, 1.1), (.1, .1, .1))
        for p, q in self.cuts:
            pen.line(p, q, .4)
        xy = list(self.outline().exterior.coords)
        p = c.beginPath(); p.moveTo(xy[0][0] * mm, xy[0][1] * mm)
        for x, y in xy[1:]: p.lineTo(x * mm, y * mm)
        p.close(); c.setStrokeGray(0); c.setLineWidth(.35 * mm); c.drawPath(p, stroke=1, fill=0)


class Page:
    def __init__(self, title, w=297, h=210):
        self.title, self.w, self.h, self.parts, self.notes = title, w, h, [], []

    def check(self):
        safe, o = box(7, 7, self.w - 7, self.h - 11), [(p.name, p.outline()) for p in self.parts]
        for i, (n, a) in enumerate(o):
            assert safe.contains(a), (self.title, n, "outside printable area", a.bounds)
            for m, b in o[i + 1:]:
                assert a.distance(b) > 1.5, (self.title, n, m, a.distance(b))
        for p in self.parts:
            polys = [Polygon(f[0]) for f in p.faces] + [Polygon(t) for t in p.tabs]
            for i, a in enumerate(polys):
                for b in polys[i + 1:]:
                    assert a.intersection(b).area < .05, (self.title, p.name, "overlap", a.intersection(b).area)

    def draw(self, pen, num, total):
        c = pen.c
        c.setPageSize((self.w * mm, self.h * mm))
        pen.text(10, self.h - 8, f"{TITLE}   {num}/{total}   {self.title}", 10, "Helvetica-Bold")
        if self.parts:
            x, y = self.w - 62, self.h - 7
            pen.line((x, y), (x + 50, y), .3)
            for t in (x, x + 50): pen.line((t, y - 1.3), (t, y + 1.3), .3)
            pen.text(x - 2, y - 1, "This line must be 5 cm:", 7, align="r")
        for p in self.parts: p.draw(pen)
        for n in self.notes: pen.text(*n[:3], **n[3])
        c.showPage()

    def note(self, x, y, s, **k):
        self.notes.append((x, y, s, k))


def prism(page, name, x, y, n, w, h, art, tab, top=True):
    p = Part(page, name)
    ins = tab * math.tan(math.pi / n) + .3
    for i in range(n):
        X = x + i * w
        p.face([(0, 0), (w, 0), (w, h), (0, h)], art(i), place(X, y))
        p.tab((X, y), (X + w, y), tab, ins, ins)
        p.tab((X + w, y + h), (X, y + h), tab, ins, ins)
        if i: p.folds.append(((X, y), (X, y + h)))
    p.tab((x + n * w, y), (x + n * w, y + h), 7, 3, 3)
    return p

def fan(page, name, ax, ay, n, b, s, art, tab=6, smooth=False):
    p = Part(page, name)
    al = 2 * math.atan(b / 2 / s)
    for i in range(n):
        f = place(ax, ay, (i - (n - 1) / 2) * al, b / 2, s)
        p.face(tri(b, s), art, f)
        if not smooth:
            ins = tab * math.tan(math.pi / n) + .3
            p.tab(f(0, 0), f(b, 0), tab, ins, ins)
            if i: p.folds.append((f(0, 0), (ax, ay)))
    p.tab(f(b, 0), (ax, ay), 5, 1.5 if smooth else 3, 10)
    return p


def base(page, pts, h, art, rim, f, corner=0):
    """base plate with its edges folded down, like a lid; corner: size of the glue flaps at the corners"""
    b = Part(page, "Base"); b.face(pts, art, f); n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]; L = math.dist(p, q); a = math.atan2(q[1] - p[1], q[0] - p[0]); e = 0 if corner else .4
        g = lambda x, y, p=p, a=a: f(*place(*p, a)(x, y)); o = [(e, -h), (L - e, -h), (L, 0), (0, 0)]
        b.face(o, [poly(o, fill=rim, stroke=None)], g); b.folds.append((g(0, 0), g(L, 0)))
        if corner: b.tab(g(L, -h), g(L, 0), corner, 1, 2)
    return b

def fit(pages, name, w, h, make):
    """put an extra part w x h in the first free place on these pages, turned if needed"""
    for g in pages:
        used = [p.outline() for p in g.parts]
        for x, y, s, k in g.notes:
            t = k.get("size", 8); L = len(s) * t * .19; dx = {"l": 0, "c": -L / 2, "r": -L}[k.get("align", "l")]
            used.append(box(x - t * .3, y + dx, x + 1, y + dx + L) if k.get("rot") else box(x + dx, y - 1, x + dx + L, y + t * .3))
        u = unary_union(used).buffer(2.2)
        for a, b, turn in ((w, h, 0), (h, w, 1)):
            for y in range(8, int(g.h - 11.1 - b) + 1, 2):
                for x in range(8, int(g.w - 7.1 - a) + 1, 2):
                    if not u.intersects(box(x, y, x + a, y + b)):
                        p = Part(g, name); make(p, place(x + h, y, math.pi / 2) if turn else place(x, y), 90 * turn); return p
    raise AssertionError((name, "no free place"))

def beam(pages, name, L, h):
    """square paper tube that makes a base strong; shorter if there is no place for the full length"""
    def make(p, f, rot):
        for i in range(4):
            p.face([(0, 0), (L, 0), (L, h), (0, h)], [rect(0, 0, L, h, fill=SNOW, stroke=None)], lambda x, y, i=i: f(x, y + i * h))
            if i: p.folds.append((f(0, i * h), f(L, i * h)))
        p.tab(f(L, 4 * h), f(0, 4 * h), 6, 1, 1); p.page.note(*f(L / 2, h * 1.3), name.upper() + ": fold into a square tube", size=8, align="c", rot=rot)
    try: return fit(pages, name, L, 4 * h + 6, make)
    except AssertionError:
        if L <= 80: raise
        return beam(pages, name, L - 5, h)

def rolled(pages, name, L, turn=80, d=8.4, n=5, h=4.8):
    """tube rolled round a pencil; the small flaps on its last turn fold open like a flower"""
    def make(p, f, rot):
        g = lambda x, y: f(x + h, y); w = math.pi * d / n
        p.face([(0, 0), (L, 0), (L, turn), (0, turn)], [rect(0, 0, L, turn, fill=SNOW, stroke=None)], g)
        for i in range(n):
            y = turn - (i + 1) * w; p.tab(g(L, y), g(L, y + w), h, .35, .35); p.tab(g(0, y + w), g(0, y), h, .35, .35)
        p.page.note(*g(L / 2 + 1, turn / 2), name.upper() + ": roll it up this way  > > >", size=min(8, L * 1.6), align="c", rot=rot + 90)
    return fit(pages, name, L + 2 * h, turn, make)

def ringcut(p, f, x, y, r, n=32):
    c = [f(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]; p.cuts += list(zip(c, c[1:]))


def build():
    P = []
    # base + trees
    g = Page("Base and trees", 210, 297); P.append(g)
    f = place((210 - PLATE) / 2, 103); base(g, [(0, 0), (PLATE, 0), (PLATE, PLATE), (0, PLATE)], RIM, plate_face(), GROUND, f, 6)
    c = PLATE / 2
    g.note(*f(c, c + 2), "GREAT HALL", size=9, align="c"); g.note(*f(c, c - 4), "door on this side", size=7, align="c")
    g.note(*f(c, c - 29), "v", size=8, align="c")
    for sx in (-1, 1):
        for sy in (-1, 1): g.note(*f(c + sx * POS, c + sy * POS - 1), "TOWER", size=7, align="c")
    g.note(*f(c + 32, c - POS + 2), "gate wall", size=7, align="c")
    for k in range(6):
        fan(g, f"Tree {k+1}", 40 + 64 * (k % 3), 92 - 40 * (k // 3), TREE_N, TB, TS, tree_face(), smooth=True)
    g.note(105, 11, "TREES x 6: cut out, roll into a cone, glue the flap inside.", size=8, align="c")
    # hall
    g = Page("Great Hall and roofs"); P.append(g)
    prism(g, "Hall", 12, 18, 4, HALL, HALL_H, hall_face, 8)
    g.note(12, 90, "GREAT HALL", size=8)
    l = Part(g, "Lid"); lx, ly = 22, 105
    l.face([(0, 0), (LID, 0), (LID, LID), (0, LID)], lid_face(), place(lx, ly))
    for k in range(4):
        q = place(lx + LID / 2, ly + LID / 2, k * math.pi / 2, LID / 2, LID / 2)
        l.face(skirt_outline(), skirt_face(), lambda x, y, q=q: q(x, y - SKIRT))
        l.folds.append((q(0, 0), q(LID, 0)))
    g.note(lx + LID / 2, ly + LID / 2 - 1, "KEEP stands here", size=7, align="c")
    g.note(lx, 184, "HALL ROOF: fold the icicles down.", size=8)
    fan(g, "Keep roof", 190, 176, 8, KROOF, KROOF_S, roof_face(KROOF, KROOF_S, 3))
    g.note(190, 180, "KEEP ROOF (8 sides)", size=8, align="c")
    # corner towers
    g = Page("Four corner towers"); P.append(g)
    for k in range(4):
        x, y = 22 + 134 * (k % 2), 16 + 94 * (k // 2)
        prism(g, f"Tower {k+1}", x, y, 4, TOW, TOW_H, tower_face, 7)
        g.note(x - 3, y + 35, f"TOWER {k+1}", size=8, rot=90, align="c")
    # walls + keep
    g = Page("Castle walls and Keep"); P.append(g)
    for k in range(4):
        x, y = 19 + 138 * (k % 2), 162 - 47 * (k // 2)
        w = Part(g, f"Wall {k+1}")
        w.face(wall_outline(), wall_face(k == 0), place(x, y))
        w.tab((x, y), (x + WALL, y), 7, 4, 4)
        w.tab((x + WALL, y), (x + WALL, y + WALL_H), 7, 2, 2)
        w.tab((x, y + WALL_H), (x, y), 7, 2, 2)
        if k == 0:
            m = x + WALL / 2
            w.folds += [((m - 9, y), (m - 9, y + 8)), ((m + 9, y), (m + 9, y + 8))]
            w.cuts.append(((m, y), (m, y + 19)))
        g.note(x + 2, y + WALL_H + BATT + 1.5, "GATE WALL" if k == 0 else f"WALL {k+1}", size=8)
    prism(g, "Keep", 40, 22, 8, KEEP, KEEP_H, keep_face, 7)
    g.note(37, 52, "KEEP (8 sides)", size=8, rot=90, align="c")
    # tower roofs + flags
    g = Page("Tower roofs and flags"); P.append(g)
    for k in range(4):
        ax, ay = 68 + 116 * (k % 2), 190 - 66 * (k // 2)
        fan(g, f"Tower roof {k+1}", ax, ay, 4, TROOF, TROOF_S, roof_face(TROOF, TROOF_S, 4))
        g.note(ax + 14, ay + 2.5, f"TOWER ROOF {k+1}", size=8)
    for k in range(5):
        x, y = 36 + 45 * k, 38
        q = Part(g, f"Flag {k+1}")
        for s in (-1, 1):
            o = [(0, -7), (s * 19, 0), (0, 7)]
            q.face(o, [poly(o, fill=BERRY, stroke=None), star(s * 6, 0, 3, fill=GOLD)], place(x, y))
        q.folds.append(((x, y - 7), (x, y + 7)))
    g.note(17, 22, "FLAGS x 5: fold around the top of a toothpick and glue the two halves together.", size=8)
    for k in (1, 2): beam(P[::-1], f"Beam {k}", 150, RIM)
    return P


# ---- picture of the finished model ------------------------------------------
AZ, EL = math.radians(27), math.radians(27)
CAM = (math.sin(AZ) * math.cos(EL), -math.cos(AZ) * math.cos(EL), math.sin(EL))
def proj(p):
    x, y, z = p
    return (x * math.cos(AZ) + y * math.sin(AZ),
            z * math.cos(EL) - (x * math.sin(AZ) - y * math.cos(AZ)) * math.sin(EL))

def draw_model(pen, X, Y, S):
    light = (-.35, -.75, .56)
    def face(o, u, v, outline, art, inside=False):
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        if sum(a*b for a, b in zip(n, CAM)) <= 0:
            if not inside: return
            art = [poly(outline, fill=SNOW)]
        f = lambda x, y: (lambda q: (X + S * q[0], Y + S * q[1]))(proj([o[i] + x*u[i] + y*v[i] for i in range(3)]))
        sh = .78 + .22 * max(0, sum(a*b for a, b in zip(n, light)))
        pen.art(art, f, sh); pen.art([poly(outline, w=.2)], f)
    def ring(cx, cy, z, n, w, outline, art, lean=0, slant=1, height=1):
        ap = w / 2 / math.tan(math.pi / n)
        for i in range(n):
            t = -math.pi / 2 + 2 * math.pi * i / n
            N, U = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            o = (cx + ap*N[0] - w/2*U[0], cy + ap*N[1] - w/2*U[1], z)
            v = (-N[0]*ap/slant, -N[1]*ap/slant, math.sqrt(slant**2-ap**2)/slant) if lean else (0, 0, 1)
            face(o, (*U, 0), v, outline, art(i))
    def sq(w, h): return [(0, 0), (w, 0), (w, h), (0, h)]
    def flag(cx, cy, z):
        a, b = proj((cx, cy, z - 2)), proj((cx, cy, z + 17))
        g = lambda x, y: (X + S * x, Y + S * y)
        pen.art([poly([a, b], stroke=WOOD, w=.5, closed=False),
                 poly([b, (b[0] + 17, b[1] - 6), (b[0], b[1] - 12)], fill=BERRY), star(b[0] + 5.5, b[1] - 6, 2.7, fill=GOLD)], g)
    def pyramid(cx, cy, z, n, b, s, art):
        ring(cx, cy, z, n, b, tri(b, s), lambda i: art, 1, s)
        return z + math.sqrt(s*s - (b / 2 / math.tan(math.pi / n))**2)
    face((-PLATE/2, -PLATE/2, 0), (1, 0, 0), (0, 1, 0), sq(PLATE, PLATE), plate_face())
    ring(0, 0, -RIM, 4, PLATE, sq(PLATE, RIM), lambda i: [poly(sq(PLATE, RIM), fill=GROUND)])
    def tower(x, y):
        ring(x, y, 0, 4, TOW, sq(TOW, TOW_H), tower_face)
        flag(x, y, pyramid(x, y, TOW_H, 4, TROOF, TROOF_S, roof_face(TROOF, TROOF_S, 4)))
    def wall(i):
        t = -math.pi / 2 + i * math.pi / 2
        N, U = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        face((POS*N[0] - WALL/2*U[0], POS*N[1] - WALL/2*U[1], 0), (*U, 0), (0, 0, 1), wall_outline(), wall_face(i == 0), True)
    def hall():
        ring(0, 0, 0, 4, HALL, sq(HALL, HALL_H), hall_face)
        ring(0, 0, HALL_H - SKIRT, 4, LID, skirt_outline(), lambda i: skirt_face())
        face((-LID/2, -LID/2, HALL_H), (1, 0, 0), (0, 1, 0), sq(LID, LID), lid_face())
        ring(0, 0, HALL_H, 8, KEEP, sq(KEEP, KEEP_H), keep_face)
        flag(0, 0, pyramid(0, 0, HALL_H + KEEP_H, 8, KROOF, KROOF_S, roof_face(KROOF, KROOF_S, 3)))
    def tree(x, y):
        a = tree_face()
        # 12-sided cone built from the same slices as the net
        for i in range(TREE_N):
            t = -math.pi/2 + 2*math.pi*i/TREE_N
            ap = TB / 2 / math.tan(math.pi / TREE_N)
            N, U = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            o = (x + ap*N[0] - TB/2*U[0], y + ap*N[1] - TB/2*U[1], 0)
            v = (-N[0]*ap/TS, -N[1]*ap/TS, math.sqrt(TS*TS-ap*ap)/TS)
            n = (U[1]*v[2], -U[0]*v[2], U[0]*v[1]-U[1]*v[0])
            if sum(p*q for p, q in zip(n, CAM)) > 0:
                f = lambda a_, b_: (lambda q: (X+S*q[0], Y+S*q[1]))(proj([o[k] + a_*(U[k] if k < 2 else 0) + b_*v[k] for k in range(3)]))
                pen.art(a, f, .78 + .22 * max(0, sum(p*q for p, q in zip(n, light))))
        ap = TB / 2 / math.tan(math.pi / TREE_N)
        ps = [proj((x, y, math.sqrt(TS*TS - ap*ap)))] + [proj((x + px, y + py, 0)) for px, py in ngon(TREE_N, TB)]
        hull = list(MultiPoint(ps).convex_hull.exterior.coords)
        pen.art([poly(hull, stroke=PINE2, w=.25)], lambda a_, b_: (X + S*a_, Y + S*b_))
    items = [((sx*POS, sy*POS), lambda sx=sx, sy=sy: tower(sx*POS, sy*POS)) for sx in (-1, 1) for sy in (-1, 1)]
    items += [((POS*math.cos(-math.pi/2+i*math.pi/2), POS*math.sin(-math.pi/2+i*math.pi/2)), lambda i=i: wall(i)) for i in range(4)]
    items += [((0, 0), hall)] + [((x, y), lambda x=x, y=y: tree(x, y)) for x, y in
              ((-45, -46), (45, -46), (-52, -112), (-26, -118), (30, -118), (112, -30))]
    for _, fn in sorted(items, key=lambda t: t[0][0]*math.sin(AZ) - t[0][1]*math.cos(AZ)): fn()


NEED = "5 toothpicks for the flags"
STEPS = [
    ("Print", "on A4 printing paper, 160 g, every page once. Choose 'Actual size' / 100%, not 'Fit to page'."),
    ("Colour", "the black and white pages before you cut anything."),
    ("Cut", "along solid lines. Fold back along dashed lines. Grey flaps get the glue."),
    ("Base:", "fold the edges down, like a lid. Fold the two beams into square tubes and glue them under the base. Now it is strong."),
    ("Great Hall:", "make a box, fold the flaps in, glue it on the base, door at the front. Fold the icicles of the hall roof down and glue the roof on top."),
    ("Keep:", "make the 8-sided tower and glue it on the hall roof. Close its pointed roof, fold the flaps in, press it on top."),
    ("4 towers:", "make each one the same way, add its roof, glue it on a TOWER square."),
    ("Walls:", "glue them between the towers along the marked lines, flaps inside. The gate goes in front. An adult can cut the gate doors open."),
    ("Finish:", "roll the trees into cones. Add flags on toothpicks."),
]

def guide(pen, total):
    c = pen.c
    c.setPageSize((297 * mm, 210 * mm))
    pen.text(14, 190, TITLE, 28, "Helvetica-Bold", rgb(ACCENT) if pen.colour else (0, 0, 0))
    pen.text(14, 182, SUBTITLE, 12); c.setFont("Helvetica", 8); c.setFillGray(0); c.drawRightString(287 * mm, 201 * mm, cover_line(HERE))
    y = 170
    for i, (h, t) in enumerate(STEPS, 1):
        pen.text(14, y, f"{i}", 15, "Helvetica-Bold", rgb(ACCENT) if pen.colour else (0, 0, 0))
        words, line, first = t.split(), "", True
        hw = c.stringWidth(h + " ", "Helvetica-Bold", 10) / mm
        pen.text(22, y, h, 10, "Helvetica-Bold")
        for w in words + [None]:
            off = hw if first else 0
            if w is None or c.stringWidth(line + w, "Helvetica", 10) / mm > 84 - off:
                pen.text(22 + off, y, line, 10); y -= 4.7; line, first = "", False
            if w: line += w + " "
        y -= 3.2
    pen.text(14, 24, "You need: scissors, glue" + (", " + NEED if NEED else "") + ".", 9)
    pen.line((14, 15), (30, 15), .35); pen.text(32, 14, "cut", 9)
    pen.line((44, 15), (60, 15), .3, (1.6, 1.1)); pen.text(62, 14, "fold back", 9)
    c.setFillGray(.88); c.rect(82 * mm, 12.5 * mm, 10 * mm, 5 * mm, stroke=0, fill=1); pen.text(94, 14, "glue", 9)
    draw_model(pen, 203, 73, .71)
    pen.text(203, 8, f"{SIZE_NOTE}  Pages: {total}", 9, align="c")
    c.showPage()


def main():
    for colour, tag in ((True, "coloured"), (False, "to-colour-in")):
        pages = build()
        for p in pages: p.check()
        out = HERE / f"{FILE}-{tag}.pdf"
        c = canvas.Canvas(str(out)); c.setTitle(f"{TITLE} ({tag})")
        c.setLineJoin(1); pen = Pen(c, colour); n = len(pages) + 1
        guide(pen, n)
        for i, p in enumerate(pages, 2):
            c.setLineJoin(1); p.draw(pen, i, n)
        c.save()
        if colour: pymupdf.open(out)[0].get_pixmap(dpi=80).save(HERE / "cover.png")          # small picture for the README
        d = HERE / f"png-{tag}"; d.mkdir(exist_ok=True)
        for i, pg in enumerate(pymupdf.open(out), 1):
            px = pg.get_pixmap(dpi=300); px.set_dpi(300, 300); px.save(d / f"page-{i}.png")
        print(out.name, n, "pages; all fit and overlap checks passed")

if __name__ == "__main__":
    main()
