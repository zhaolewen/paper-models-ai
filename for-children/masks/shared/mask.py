"""Helpers for the masks: eye holes, head straps, and the picture of a child who wears the mask. Sizes in mm.
In every mask the point (0, 0) lies in the middle between the eyes."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from scene import *
from make_castle import star, rect
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

INK, WHITE = "#2B2A4C", "#FFFFFF"
EYE, EW, EH = 29, 20, 14          # middle of an eye hole, half its width, half its height: fits eyes 48 to 66 mm apart
BAND, GLUE = 26, 12               # height of a strap and of the flap on the mask, length of the glued end
SKIN, HAIR, SHIRT = "#EFC29C", "#6B4530", "#6FB7A6"

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, "w": .35, **k})
def line(pts, w=.5): return P(pts, None, w=w, closed=False)
def oval(cx, cy, a, b, n=60): return [(cx + a * math.cos(2 * math.pi * k / n), cy + b * math.sin(2 * math.pi * k / n)) for k in range(n)]
def geo(g, fill, **k):
    """shapely shape -> artwork"""
    return [P(list(q.exterior.coords)[:-1], fill, **k) for q in getattr(g, "geoms", [g]) if not q.is_empty and q.area > 1]
def smooth(pts, n=10):
    """soft curve through these points (open)"""
    q = [pts[0]] + pts + [pts[-1]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out + [pts[-1]]
def mirror(pts): return [(-x, y) for x, y in pts]

def cutline(part, f, pts, closed=True):
    q = [f(*p) for p in pts]; part.cuts += list(zip(q, q[1:] + q[:1] if closed else q[1:]))
def hole(page, part, f, pts, label="cut out"):
    part.faces[0][1].append(P(pts, WHITE)); cutline(part, f, pts)
    cx, cy = (sum(p[i] for p in pts) / len(pts) for i in (0, 1)); page.note(*f(cx, cy - 1), label, size=8, align="c")

def flaps(page, part, f, side, y0, y1, colour):
    """the two flaps that hold the straps; a strap is glued behind each of them"""
    for s in (-1, 1):
        o = [(s * side, y0), (s * (side + GLUE), y0 + .8), (s * (side + GLUE), y1 - .8), (s * side, y1)]
        part.face(o, [P(o, colour, stroke=None)], f); part.folds.append((f(s * side, y0), f(s * side, y1)))
        page.note(*f(s * (side + GLUE / 2) + 1, (y0 + y1) / 2), "strap behind", size=7, align="c", rot=90)

# A strap turns over when it goes to the other side of the head. So the two straps that are glued on have their slits in the
# same edge on the page; on the head one is above and one below, and they hook into each other. Lengths count from the glued end.
def strap(page, name, f, L, rot, text, glue=False, top=(), bottom=(), colour="#FFFFFF"):
    """head strap from (0, 0) to (L, BAND). top, bottom: places of the slits; several slits in one edge get numbers"""
    p = Part(page, name); a = GLUE if glue else 0
    p.face([(a, 0), (L, 0), (L, BAND), (a, BAND)], [rect(a, 0, L - a, BAND, fill=colour, stroke=None)], f)
    if glue:
        p.tab(f(a, BAND), f(a, 0), GLUE, 0, 0); p.folds.clear()          # glued flat: no fold here
    for xs, y0, y1 in ((top, BAND, BAND / 2 - 1), (bottom, 0, BAND / 2 + 1)):
        for i, x in enumerate(xs, 1):
            if len(xs) == 1: p.cuts.append((f(x, y0), f(x, y1))); continue
            page.slits.append((f(x, y0), f(x, y1)))
            page.note(*f(x, y1 + (2 if y1 > y0 else -4)), str(i), size=8, align="c", rot=rot)
    page.note(*f(*text[0]), text[1], size=8, align="c", rot=rot)
    return p

class MaskPage(Page):
    """page that also draws the thin lines of the numbered slits"""
    def __init__(self, *a): super().__init__(*a); self.slits = []
    def draw(self, pen, num, total):
        show = pen.c.showPage; pen.c.showPage = lambda: None
        try: super().draw(pen, num, total)
        finally: pen.c.showPage = show
        for p, q in self.slits: pen.line(p, q, .25, col=(.35, .35, .35))
        show()

def child(pen, f, smile=True):
    """head and shoulders, seen from the front"""
    a = [P(smooth([(-104, -155), (-98, -150), (-70, -142), (-26, -132), (26, -132), (70, -142), (98, -150), (104, -155)]), SHIRT)]
    a += [P([(-22, -90), (22, -90), (24, -134), (0, -146), (-24, -134)], SKIN), P(oval(0, 8, 82, 100), HAIR)]
    a += [P(oval(s * 73, -10, 10, 17), SKIN) for s in (-1, 1)]
    face = Polygon(oval(0, -10, 71, 95)); a += geo(face, SKIN)
    a += geo(face.difference(Polygon(oval(0, -62, 92, 104))).buffer(.3), HAIR)
    for s in (-1, 1): a += [P(oval(s * 27, 0, 10, 8), WHITE), P(oval(s * 27, 0, 5, 6), INK), P(oval(s * 27 + 2, 2.4, 1.6, 1.8), WHITE, stroke=None)]
    a.append(line(smooth([(-8, -34), (0, -38), (8, -34)]), .5))
    if smile: a.append(P(smooth([(-20, -60), (0, -70), (20, -60)]) + smooth([(20, -60), (0, -62), (-20, -60)]), "#C9504A"))
    pen.art(a, f)

def worn(pen, X, Y, S, layers, smile=True):
    """the mask on a child. layers: (outline, holes, art, (x, y) -> (x, y), shade); the holes really show the face"""
    f = lambda x, y: (X + S * x, Y + S * y); child(pen, f, smile); c = pen.c
    for outline, holes, art, g, shade in layers:
        h = lambda x, y, g=g: f(*g(x, y)); c.saveState(); p = c.beginPath()
        for ring in [outline] + holes:
            q = [h(*t) for t in ring]; p.moveTo(q[0][0] * mc.mm, q[0][1] * mc.mm)
            for x, y in q[1:]: p.lineTo(x * mc.mm, y * mc.mm)
            p.close()
        c.clipPath(p, stroke=0, fill=0, fillMode=0); pen.art(art, h, shade); c.restoreState()
        pen.art([P(r, None, w=.3) for r in [outline] + holes], h)

def hook_picture(pen, X, Y):
    """how two straps hook into each other"""
    f = lambda x, y: (X + x, Y + y)
    pen.art([P([(-44, 0), (10, 0), (10, 11), (-44, 11)], "#DDEBF7"), P([(-10, 16), (44, 16), (44, 27), (-10, 27)], "#FBE3B5")], f)
    pen.line(f(0, 11), f(0, 5), .5); pen.line(f(0, 16), f(0, 22), .5)
    pen.line(f(-22, 25), f(-22, 15), .4); pen.line(f(-22, 15), f(-23.6, 17.6), .4); pen.line(f(-22, 15), f(-20.4, 17.6), .4)
    pen.text(X, Y - 5, "At the back of the head: slide the two slits into each other.", 9, align="c")

SAFE = ("Careful:", "you see less at the sides with a mask on. Take it off to run, climb or cross a road.")
def setup(here, file, title, sub, accent, size, steps, build, draw):
    mc.HERE, mc.FILE, mc.TITLE, mc.SUBTITLE, mc.ACCENT, mc.SIZE_NOTE = here, file, title, sub, accent, size
    mc.NEED = "a craft knife (for an adult)"; mc.STEPS = mc.STEPS[:1] + steps; mc.build, mc.draw_model = build, draw
