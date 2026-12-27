# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Santa's Starlight Sledge: an original paper model on A4. Run: uv run make_santa.py   Sizes in mm.
Model axes: the sledge drives towards -x, z is up, -y is the side you see in the picture."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from scene import *
from make_castle import star, wave

RED, GREEN, GOLD, WHITE, SKIN, BLACK, BROWN, BROWN2, SACK, SNOW, INK = "#C8372D", "#2F6B4F", "#EDB84A", "#FFFFFF", "#F4CBA8", "#33302E", "#A9744A", "#6E472B", "#C99A5B", "#E6F1F7", "#4A3630"
SL, SW, HF, HB = 90, 46, 26, 44                    # sledge length, width, front and back height
SIDE = [(0, 0), (90, 0), (90, 44), (77, 44), (62, 25), (40, 20), (14, 22), (0, 26)]
RUN = [(0, 0), (92, 0), (96, 4), (90, 13), (10, 13), (3, 9), (-6, 11), (-8, 17), (-12, 22), (-17, 16), (-13, 6)]
RH = 13
BW, BH, HAT = 30, 62, 38                           # Santa: width, height, hat
KW, KH, KT = 28, 44, 20                            # sack
GW, GH = 22, 30                                    # present
DL, DH, DW, DB = 44, 40, 14, 18                    # reindeer: length, height, width, body depth
DEER = [(0, 0), (8, 0), (9, 22), (35, 22), (36, 0), (44, 0), (44, 40), (0, 40)]
HEAD = [(0, 0), (13, 0), (14, 13), (24, 13), (27, 17), (25, 22), (15, 26), (21, 33), (20, 40), (16, 39), (13, 33), (13, 44), (8, 44), (7, 32), (0, 28)]
FOOT, MARK = 5, "#C3D6E2"                          # glue flaps under the feet, and the places for glue on the snow
DX, DY = -76, 17                                   # reindeer place

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, **k})
def box_(x0, y0, x1, y1, fill, **k): return P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, **k)
def rect(w, h): return [(0, 0), (w, 0), (w, h), (0, h)]
def st(x, y, r, c=GOLD): return star(x, y, r, fill=c, stroke=INK)
def flip(art, w=0): return [([(w - x, y) for x, y in p], *r) for p, *r in art]

def side_art():
    a = [P(SIDE, GREEN, stroke=None), box_(0, 0, 90, 4, GOLD)]
    top = SIDE[2:]
    a.append(P(top + [(x, y - 3.5) for x, y in top[::-1]], GOLD))
    return a + [st(77, 24, 7.5), st(54, 12, 3.5), st(38, 11.5, 3.5), st(22, 12, 3.5), P(circle(8, 12, 2.4), RED), P(circle(64, 13, 2), RED)]
def front_art(): return [P(rect(SW, HF), GREEN, stroke=None), box_(0, 0, SW, 4, GOLD), box_(0, HF - 3.5, SW, HF, GOLD), st(SW / 2, 13, 6), P(circle(9, 13, 2.4), RED), P(circle(SW - 9, 13, 2.4), RED)]
def back_art(): return [P(rect(SW, HB), GREEN, stroke=None), box_(0, 0, SW, 4, GOLD), box_(0, HB - 3.5, SW, HB, GOLD), st(SW / 2, 23, 11), st(8, 12, 3), st(SW - 8, 12, 3), st(8, 33, 3), st(SW - 8, 33, 3)]
def run_art(): return [P(RUN, GOLD, stroke=None), box_(0, 0, 92, 3, BROWN2)] + [P([(x, 3), (x + 14, 3), (x + 11, 10), (x + 3, 10)], RED) for x in (14, 34, 54, 74)]

def santa(k):
    """k = 0 is the face"""
    w, c = BW, BW / 2
    a = [P(rect(w, BH), RED, stroke=None), box_(0, 0, w, 6, WHITE), box_(0, 25, w, 30, BLACK)]
    if k == 0:
        a += [box_(c - 3, 6, c + 3, 53, WHITE), box_(c - 4.5, 24, c + 4.5, 31, GOLD), box_(c - 2.4, 26, c + 2.4, 29, BLACK)]
        a += [box_(3, 42, w - 3, 54, SKIN)]
        a.append(P([(0, 54), (0, 42), (4, 36), (9, 33), (c, 30.5), (w - 9, 33), (w - 4, 36), (w, 42), (w, 54), (w - 4, 54), (w - 5, 46), (c, 44), (5, 46), (4, 54)], WHITE))
        a += [P([(c, 46.5), (c - 8, 46), (c - 10, 43), (c - 4, 42), (c, 44), (c + 4, 42), (c + 10, 43), (c + 8, 46)], WHITE)]
        a += [P(circle(c, 47.8, 1.9), RED), P(circle(c - 5, 50.3, 1), BLACK), P(circle(c + 5, 50.3, 1), BLACK)]
        a.append(P([(c + 2 * math.cos(math.radians(t)), 41 + 1.6 * math.sin(math.radians(t))) for t in range(200, 341, 20)], None, w=.35, closed=False))
    elif k == 2:
        a.append(P([(0, 54), (w, 54), (w, 42)] + wave(w, 0, 42, 2, 4)[1:], WHITE))
    else:
        c_, s_ = math.cos(.3), math.sin(.3); from shapely.geometry import Polygon, box
        q = Polygon([(x * c_ - y * s_ - 13, 27 + x * s_ + y * c_) for x, y in ARM]).intersection(box(0, 0, w, BH)); q = [(x if k == 1 else w - x, y) for x, y in q.exterior.coords]
        a.append(P(q[:-1], WHITE))                 # place of the arm
        near = [(0, 54), (w, 54), (w, 42), (20, 38), (8, 38), (0, 42)]
        a.append(P(near, WHITE))
    return a + [box_(0, 54, w, BH, WHITE)]
def hat(k):
    t = [(0, 0), (BW, 0), (BW / 2, HAT)]; q = BW / 2 * .24
    return t, [P(t, RED, stroke=None), P([(BW / 2 - q, HAT * .76), (BW / 2 + q, HAT * .76), (BW / 2, HAT)], WHITE)]
def sack(k):
    w = KW
    a = [P(rect(w, KH), SACK, stroke=None)]
    if k % 2 == 0: a += [box_(6, 10, 22, 26, RED), st(14, 18, 5.5)]
    else: a += [box_(8, 9, 17, 18, GREEN), P(circle(20, 26, 2.5), GOLD), P(circle(7, 28, 2.5), WHITE)]
    return a + [box_(0, KH - 6, w, KH - 2, GREEN)]
def knot(k):
    t = [(0, 0), (KW, 0), (KW / 2, KT)]; return t, [P(t, SACK, stroke=None), P([(7, 0), (KW / 2, KT * .7), (KW - 7, 0)], BROWN)]
def gift(k): return [P(rect(GW, GH), RED if k % 2 else WHITE, stroke=None), box_(GW / 2 - 2.5, 0, GW / 2 + 2.5, GH, GOLD)]
def lid(): return [P(rect(GW, GW), WHITE, stroke=None), box_(8.5, 0, 13.5, GW, GOLD), box_(0, 8.5, GW, 13.5, GOLD), P([(11, 11), (3, 16), (3, 6)], RED), P([(11, 11), (19, 16), (19, 6)], RED)]
ARM = [(0, 1), (3, 0), (30, 0), (33, 4), (30, 9), (3, 9), (0, 7)]     # x = 0 is the mitten
def arm(): return [P(ARM, RED, stroke=None), P([(0, 1), (3, 0), (9, 0), (9, 9), (3, 9), (0, 7)], GREEN), box_(9, 0, 12.5, 9, WHITE)]

def deer_side():
    """x = 0 is the front"""
    a = [P(DEER, BROWN, stroke=None), P([(0, 0), (8, 0), (8.3, 5), (0, 5)], BROWN2), P([(36, 0), (44, 0), (44, 5), (35.7, 5)], BROWN2)]
    a += [P([(14, 40), (30, 40), (30, 27), (14, 27)], RED), P([(14, 30), (30, 30), (30, 27), (14, 27)], GOLD), st(22, 35, 3.2)]
    return a + [box_(3, 22, 6, 40, GREEN)]
def deer_top(): return [P(rect(DL, DW), BROWN, stroke=None), box_(14, 0, 30, DW, RED), box_(3, 0, 6, DW, GREEN)]
def deer_end(tail): return [P(rect(DW, DB), BROWN, stroke=None)] + ([P([(4, 16), (10, 16), (7, 7)], WHITE)] if tail else [P([(3, 0), (11, 0), (9, 11), (5, 11)], WHITE)])
def head_art():
    a = [P(HEAD, BROWN, stroke=None), P([(15, 26), (21, 33), (20, 40), (16, 39), (13, 33), (13, 44), (8, 44), (7, 32), (0, 28), (6, 27)], GOLD)]
    return a + [P([(0, 4), (13.3, 4), (13.7, 9), (0, 9)], GREEN), P([(27, 17), (25.9, 19.5), (22.5, 18), (24, 13.8)], BLACK), P(circle(15.5, 21, 1.3), BLACK), P([(2, 21), (8, 24), (7, 18)], BROWN2)]

PLATE = [(-86, -36), (98, -36), (106, -26), (106, 27), (98, 37), (-86, 37), (-94, 27), (-94, -26)]; RIM = 6
def plate_art():
    a = [P(PLATE, SNOW, stroke=None)]
    for s in (-1, 1): a.append(box_(0, s * 17 - 1.5, 92, s * 17 + 1.5, MARK))
    for s in (-1, 1):
        for x in (0, 36):
            for e in (-1, 1): a.append(box_(DX + x, min(s * DY + e * DW / 2, s * DY + e * (DW / 2 - FOOT)), DX + x + 8, max(s * DY + e * DW / 2, s * DY + e * (DW / 2 - FOOT)), MARK))      # the flaps of the feet
    return a + [st(x, y, r, WHITE) for x, y, r in ((-14, 29, 4), (-15, -28, 4), (99, 0, 4), (45, 0, 5), (-86, 0, 3), (40, 29, 3), (60, -28, 3))]

def tower(page, name, x, y, w, h, art, tab, tip=None, s=0):
    p = Part(page, name)
    for i in range(4):
        X = x + i * w; p.face(rect(w, h), art(i), place(X, y)); p.tab((X, y), (X + w, y), tab, tab + .3, tab + .3)
        if i: p.folds.append(((X, y), (X, y + h)))
        if tip:
            t, a = tip(i); p.face(t, a, place(X, y + h)); p.folds.append(((X, y + h), (X + w, y + h)))
            p.tab((X + w, y + h), (X + w / 2, y + h + s), 4, 4 / math.tan(min(1.4, 2 * math.atan(w / 2 / s))) + 1, 6)
    p.tab((x + 4 * w, y), (x + 4 * w, y + h), 7, 3, 3); return p

def build():
    out = []
    g = Page("Sledge"); out.append(g)
    p = Part(g, "Sledge"); x, y = 36, 82
    p.face(rect(SL, SW), [P(rect(SL, SW), WHITE, stroke=None), box_(6, 4.5, 86, 7.5, SNOW), box_(6, SW - 7.5, 86, SW - 4.5, SNOW)], place(x, y))
    p.face(SIDE, side_art(), place(x, y + SW)); p.face([(SL - a, b) for a, b in SIDE], flip(side_art(), SL), place(x + SL, y, math.pi))
    F, B = place(x, y, math.pi / 2), place(x + SL, y + SW, -math.pi / 2)
    for f, h, art in ((F, HF, front_art()), (B, HB, back_art())):
        p.face(rect(SW, h), art, f); p.tab(f(SW, 0), f(SW, h), 6, 2, 3); p.tab(f(0, h), f(0, 0), 6, 3, 2); p.folds.append((f(0, 0), f(SW, 0)))
    p.folds += [((x, y), (x + SL, y)), ((x, y + SW), (x + SL, y + SW))]
    g.note(x + SL / 2, y + SW / 2 + 1, "bottom: the runners go on the two blue lines", size=7, align="c")
    g.note(12, 190, "SLEDGE: fold all four sides back, glue the flaps inside.", size=8)
    for k in range(2):
        r = Part(g, f"Runner {k+1}"); x, y = 192, 150 - 74 * k
        f, m = (lambda a, b, x=x, y=y: (x + a, y + b)), (lambda a, b, x=x, y=y: (x + a, y - b))
        r.face(RUN, run_art(), f); r.face(RUN, run_art(), m); r.folds.append((f(0, 0), f(92, 0)))
        r.tab(f(90, RH), f(10, RH), 5, 2, 2); r.valleys.append(r.folds.pop()); r.tab(m(10, RH), m(90, RH), 5, 2, 2); r.valleys.append(r.folds.pop())
        g.note(235, y - 26, f"RUNNER {k+1}", size=8, align="c")
    g.note(235, 34, "RUNNERS: fold in the middle, glue together.", size=8, align="c")
    g.note(235, 29, "Dotted lines: fold the two flaps outwards.", size=8, align="c")

    g = Page("Santa, his sack and a present"); out.append(g)
    tower(g, "Santa", 16, 86, BW, BH, santa, 7, hat, HAT); g.note(13, 117, "SANTA", size=8, rot=90, align="c")
    tower(g, "Sack", 160, 122, KW, KH, sack, 7, knot, KT); g.note(157, 144, "SACK", size=8, rot=90, align="c")
    p = tower(g, "Present", 172, 38, GW, GH, gift, 6); x, y = 172 + GW, 38 + GH
    p.face(rect(GW, GW), lid(), place(x, y)); p.folds.append(((x, y), (x + GW, y)))
    p.tab((x + GW, y), (x + GW, y + GW), 5, 3, 3); p.tab((x + GW, y + GW), (x, y + GW), 5, 3, 3); p.tab((x, y + GW), (x, y), 5, 3, 3)
    g.note(169, 53, "PRESENT", size=8, rot=90, align="c")
    for k, s in enumerate((1, -1)):
        a = Part(g, f"Arm {k+1}"); x = 35 if s > 0 else 125
        a.face(ARM, arm(), lambda u, v, x=x, s=s: (x + s * u, 50 + v))
    g.note(80, 40, "ARMS: glue the round end to Santa's sides, green mittens to the front.", size=8, align="c")

    g = Page("Two reindeer and the snow"); out.append(g)
    for k in range(2):
        d = Part(g, f"Reindeer {k+1}"); x, y = 30 + 92 * k, 139.8
        d.face(rect(DL, DW), deer_top(), place(x, y))
        d.face(DEER, flip(deer_side(), DL), place(x + DL, y + DW + DH, math.pi))
        d.face(DEER, deer_side(), place(x, y - DH))
        for u in (0, DL - 8):                      # a flap under every foot
            d.tab((x + u, y - DH), (x + u + 8, y - DH), FOOT, 1, 1); d.tab((x + u + 8, y + DW + DH), (x + u, y + DW + DH), FOOT, 1, 1)
        d.cuts.append(((x + .8, y + DW / 2), (x + 14.2, y + DW / 2)))
        d.folds += [((x, y), (x + DL, y)), ((x, y + DW), (x + DL, y + DW))]
        for f, t in ((place(x - DB, y + DW, -math.pi / 2), 0), (place(x + DL + DB, y, math.pi / 2), 1)):
            d.face(rect(DW, DB), deer_end(t), f); d.folds.append((f(DW, DB), f(0, DB)))
            d.tab(f(DW, 0), f(DW, DB), 5, 1.5, 2); d.tab(f(0, DB), f(0, 0), 5, 2, 1.5)
        h = Part(g, f"Head {k+1}"); hx, hy = 256, 142 - 68 * k
        for s in (1, -1):
            m = lambda a, b, s=s, hx=hx, hy=hy: (hx + s * a, hy + b)
            h.face(HEAD, head_art() if s > 0 else head_art(), m); e = (m(0, 0), m(13, 0)); h.tab(*(e if s > 0 else e[::-1]), 6, 1, 1); h.valleys.append(h.folds.pop())
        h.folds.append(((hx, hy), (hx, hy + 28)))
        g.note(hx, hy - 11, f"HEAD {k+1}", size=8, align="c")
    g.note(256, 52, "HEADS: fold in the middle, glue", size=8, align="c"); g.note(256, 47, "together, flaps outwards.", size=8, align="c")
    mc.base(g, PLATE, RIM, plate_art(), WHITE, place(108, 50)); g.note(153, 60, "SLEDGE", size=7, align="c"); g.note(54, 49, "REINDEER", size=7, align="c")
    for k in (1, 2): mc.beam(out[::-1], f"Beam {k}", 130, RIM)
    return out

def draw_model(pen, X, Y, S):
    s = Scene(pen, X - 7, Y - 2, .76, 52, INK); up, X1, Y1 = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    s.face((0, 0, 0), X1, Y1, PLATE, plate_art())
    for p, q in zip(PLATE, PLATE[1:] + PLATE[:1]):
        n = math.dist(p, q); s.face((*p, -RIM), ((q[0] - p[0]) / n, (q[1] - p[1]) / n, 0), up, rect(n, RIM), [P(rect(n, RIM), WHITE)])
    for y in (17, -17): s.face((0, y, 0), X1, up, RUN, run_art())
    z, a = RH, SW / 2
    s.face((0, -a, z), X1, Y1, rect(SL, SW), [P(rect(SL, SW), WHITE)])
    s.face((SL, a, z), (-1, 0, 0), up, [(SL - u, v) for u, v in SIDE], flip(side_art(), SL), True)
    s.face((SL, -a, z), Y1, up, rect(SW, HB), back_art(), True)
    def ring(cx, w, h, art, tip=None, t=0):
        for k in range(4):
            q = math.pi + k * math.pi / 2; n, u = (round(math.cos(q)), round(math.sin(q))), (-round(math.sin(q)), round(math.cos(q)))
            o = (cx + n[0] * w / 2 - u[0] * w / 2, n[1] * w / 2 - u[1] * w / 2)
            s.face((*o, z), (*u, 0), up, rect(w, h), art(k))
            if tip:
                pts, ar = tip(k); s.face((*o, z + h), (*u, 0), (-n[0] * w / 2 / t, -n[1] * w / 2 / t, math.sqrt(t * t - w * w / 4) / t), pts, ar)
    ring(74, KW, KH, sack, knot, KT); ring(43, BW, BH, santa, hat, HAT)
    c, d = math.cos(.3), math.sin(.3)
    s.face((15, -BW / 2 - .5, z + 27), (c, 0, d), (-d, 0, c), ARM, arm())
    ring(14, GW, GH, gift); s.face((3, -GW / 2, z + GH), X1, Y1, rect(GW, GW), lid())
    s.face((0, a, z), (0, -1, 0), up, rect(SW, HF), front_art()); s.face((0, -a, z), X1, up, SIDE, side_art())
    for y in (DY, -DY):
        b = DW / 2
        s.face((DX + DL, y + b, 0), (-1, 0, 0), up, DEER, flip(deer_side(), DL), True)
        s.face((DX, y + b, DH - DB), (0, -1, 0), up, rect(DW, DB), deer_end(0))
        s.face((DX, y - b, 0), X1, up, DEER, deer_side()); s.face((DX, y - b, DH), X1, Y1, rect(DL, DW), deer_top())
        s.face((DX + 14, y, DH), X1, up, [(-u, v) for u, v in HEAD][::-1], flip(head_art()))
        s.line((DX + 6, y - b if y < 0 else y, DH - 4), (15, -BW / 2 - 1, z + 30), BROWN2, .5)

if __name__ == "__main__":
    mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "santa-sledge", "Santa's Starlight Sledge", RED
    mc.SUBTITLE, mc.SIZE_NOTE = "A Christmas model to print, cut, fold and glue", "Finished size: about 21 cm long and 11 cm tall."
    mc.NEED = "30 cm of thread"; mc.build, mc.draw_model = build, draw_model
    mc.STEPS = mc.STEPS[:3] + [
        ("Sledge:", "fold up the four sides and glue the flaps inside. Glue the two runners under it, curls to the front (the low end)."),
        ("Santa:", "fold him into a box, glue the long flap, then close his hat, one small flap at a time. Glue his arms on the marks."),
        ("Load up:", "make the sack the same way, and the present. Glue the sack at the back, Santa in the middle and the present in front."),
        ("Reindeer:", "fold the sides down and glue the front and back flaps inside. Fold the flaps of the feet inwards. Cut the slot in the back, push the flaps of the head through and glue them underneath, nose to the front."),
        ("Snow:", "fold its edges down. Glue the beams into square tubes and put them under it. Glue the feet on the small blue marks. Put glue on the bottom edge of the runners and set them on the long marks."),
        ("Reins:", "tie or glue thread from Santa to the reindeer."),
    ]
    mc.main()
