# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Minty Roller: an original paper car with turning wheels, on A4. Run: uv run make_car.py   Sizes in mm.
Model axes: front at x=0 (drives towards -x), z up, -y is the side you see in the picture."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from scene import *
from shapely.geometry import MultiPoint

MINT, MINT2, CREAM, CORAL, GLASS, TYRE, GREY, LAMP, WHITE, INK = "#79CDB0", "#3E9C80", "#FBF3DF", "#EE6C5B", "#BFE3F0", "#3A3D46", "#C9CDD2", "#FBD65C", "#FFFFFF", "#33413F"
L, W, H = 130, 50, 24                              # body
AX = (27, 103)                                     # axle places, from the front
R, TUBE, TUBE_L, TH = 15, 5, 56, 4                 # wheel radius, square axle tube, its length, wheel thickness
Z = R + TUBE / 2                                   # height of the car's underside: tube sits on top of the axle
C0, CL, CW, CH, CF, CB, CS = 36, 72, 44, 24, 16, 10, 4   # cabin: front x, base length/width, height, slopes front/back/side
TL, TW = CL - CF - CB, CW - 2 * CS

def P(pts, fill=None, **k): return poly(pts, fill=fill, **{"stroke": INK, **k})
def box_(x0, y0, x1, y1, fill, **k): return P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, **k)
def rect(w, h): return [(0, 0), (w, 0), (w, h), (0, h)]

def side_art(near):
    a = [P(rect(L, H), MINT, stroke=None), box_(0, 12.5, L, 16, CREAM), box_(0, 0, L, 3, MINT2)]
    for x in AX:                                   # dark wheel arch around the real axle
        arc = [(x + 18 * math.cos(t), -TUBE / 2 + 18 * math.sin(t)) for t in [math.radians(8 + 164 * k / 24) for k in range(25)]]
        a.append(P([(x + 17.8, 0)] + [p for p in arc if p[1] > 0] + [(x - 17.8, 0)], TYRE))
    a += [P([(48, 3), (82, 3), (82, H - 1.5), (48, H - 1.5)], None), box_(75, 17.5, 80, 19.5, GREY), P(circle(5, 18.5, 2.4), LAMP), box_(L - 6, 16.5, L - 2, 21, CORAL)]
    return a if near else [([(L - x, y) for x, y in p], *r) for p, *r in a]
def front_art():
    a = [P(rect(W, H), MINT, stroke=None), box_(0, 0, W, 5, GREY), P([(15, 8), (35, 8), (32, 15), (18, 15)], TYRE)]
    a += [P([(x, 8), (x, 15)], None, stroke=GREY, w=.4, closed=False) for x in (20, 23.3, 26.7, 30)]
    for x in (8, W - 8): a += [P(circle(x, 14, 5.2), CREAM), P(circle(x, 14, 3.8), LAMP)]
    return a
def back_art():
    a = [P(rect(W, H), MINT, stroke=None), box_(0, 0, W, 5, GREY), box_(16, 8, 34, 14, CREAM), P([(8, 17.5), (42, 17.5)], None, closed=False)]
    for i, x in enumerate((19.5, 23.2, 26.9, 30.5)): a.append(P(circle(x, 11, 1.2), (CORAL, MINT2)[i % 2]))
    for x in (4, W - 10): a.append(box_(x, 8, x + 6, 15, CORAL))
    return a
def top_art():
    a = [P(rect(L, W), MINT, stroke=None)]
    for y in (17, 27): a.append(box_(0, y, L, y + 6, CREAM))
    return a + [box_(C0, 3, C0 + CL, W - 3, WHITE)]
def under_art():
    a = [P(rect(L, W), GREY, stroke=None)]
    return a + [box_(x - TUBE / 2, 0, x + TUBE / 2, W, WHITE) for x in AX]

def cab(k):
    """cabin wall k (0 near side, 1 back, 2 far side, 3 front): outline and slanted height"""
    w, a, b, d = ((CL, CF, CB, CS), (CW, CS, CS, CB), (CL, CB, CF, CS), (CW, CS, CS, CF))[k]
    s = math.hypot(CH, d); return [(0, 0), (w, 0), (w - b, s), (a, s)], a, s, d
def cab_art(k):
    o, a, s, d = cab(k); w = o[1][0]; b = w - o[2][0]
    x0, x1 = (lambda y: a * y / s), (lambda y: w - b * y / s)
    quad = lambda l, r, y0, y1: P([(l(y0), y0), (r(y0), y0), (r(y1), y1), (l(y1), y1)], GLASS)
    y0, y1 = 4, s - 3.5; r = [P(o, MINT, stroke=None)]
    if k % 2 == 0:
        m = 40 if k == 0 else CL - 40
        r += [quad(lambda y: x0(y) + 4, lambda y: m - 1.7, y0, y1), quad(lambda y: m + 1.7, lambda y: x1(y) - 4, y0, y1)]
    else: r.append(quad(lambda y: x0(y) + 3.5, lambda y: x1(y) - 3.5, y0, y1))
    return r
def roof_art(): return [P(rect(TL, TW), CREAM, stroke=None), box_(0, 15, TL, 21, CORAL), box_(9, 5, 27, TW - 5, GLASS)]

def wheel(outer):
    a = [P(circle(0, 0, R, 60), TYRE, stroke=None)]
    if outer:
        a += [P(circle(0, 0, 10), CREAM), P(circle(0, 0, 8.2), CORAL)]
        for k in range(5):
            t = 2 * math.pi * k / 5; a.append(P(circle(5.4 * math.cos(t), 5.4 * math.sin(t), 1.5, 16), CREAM))
    else: a.append(P(circle(0, 0, 8), GREY))
    return a + [P(circle(0, 0, 1.6, 20), WHITE)]

def cross_net(page, name, x, y, w, h, top, walls, tab):
    """box without a bottom: lid in the middle, walls fold down. walls: (outline, art, left top inset, height)"""
    p = Part(page, name); p.face(rect(w, h), top, place(x, y))
    for k, (o, art, a, s) in enumerate(walls):
        ox, oy = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))[k]; f = place(ox, oy, k * math.pi / 2, a, s)
        p.face(o, art, f); q = [f(*c) for c in o]; p.folds.append((q[3], q[2])); p.tab(q[0], q[1], tab, tab + .5, tab + .5)
        if k % 2 == 0: p.tab(q[1], q[2], 6, 2, 6); p.tab(q[3], q[0], 6, 6, 2)
    return p

def build():
    out = []
    g = Page("Body, underside and axle tubes"); out.append(g)
    cross_net(g, "Body", 42, 118, L, W, top_art(), [(rect(L, H), side_art(True), 0, H), (rect(W, H), back_art(), 0, H), (rect(L, H), side_art(False), 0, H), (rect(W, H), front_art(), 0, H)], 6)
    g.note(42 + C0 + CL / 2, 142, "CABIN", size=8, align="c"); g.note(14, 188, "BODY", size=8)
    u = Part(g, "Underside"); u.face(rect(L, W), under_art(), place(42, 20)); g.note(107, 44, "UNDERSIDE", size=8, align="c")
    g.note(107, 38, "axle tubes go on the two white strips", size=7, align="c")
    for k in range(2):
        t = Part(g, f"Tube {k+1}"); x, y = 220, 140 - 45 * k
        for i in range(4):
            t.face(rect(TUBE_L, TUBE), [P(rect(TUBE_L, TUBE), GREY, stroke=None)], place(x, y + i * TUBE))
            if i: t.folds.append(((x, y + i * TUBE), (x + TUBE_L, y + i * TUBE)))
        t.tab((x + TUBE_L, y + 4 * TUBE), (x, y + 4 * TUBE), 4.5, .5, .5); g.note(x + 28, y - 6, f"AXLE TUBE {k+1}", size=8, align="c")
    for i, s in enumerate(("Fold each tube into a long square", "pipe and glue it. A skewer must", "spin easily inside.")): g.note(248, 75 - 5 * i, s, size=8, align="c")

    g = Page("Cabin and wheels"); out.append(g)
    walls = [(cab(k)[0], cab_art(k), cab(k)[1], cab(k)[2]) for k in range(4)]
    cross_net(g, "Cabin", 58, 116, TL, TW, roof_art(), walls, 6); g.note(14, 188, "CABIN: fold the walls down, glue the corners.", size=8)
    for k in range(8):
        x, y = 160 + 35 * (k % 4), 160 - 40 * (k // 4); d = Part(g, f"Wheel {k+1}"); d.face(circle(0, 0, R, 60), wheel(k < 4), place(x, y))
    g.note(212, 180, "WHEELS, outside x 4", size=8, align="c"); g.note(212, 99, "WHEELS, inside x 4", size=8, align="c")
    for i, s in enumerate(("You also need:", "- 2 wooden skewers (3 mm thick), each cut to 7 cm by an adult",
                           "- thick cardboard, 3 to 4 mm: cut 4 circles as big as the wheels",
                           "Each wheel is a sandwich: outside, cardboard, inside. Glue it, press it flat, then make a hole in the exact middle.",
                           "Glue the wheels to the skewers, but never put glue on the tubes: the skewers must turn freely.")):
        g.note(20, 48 - 6 * i, s, size=9, font="Helvetica-Bold" if i == 0 else "Helvetica")
    return out

def draw_model(pen, X, Y, S):
    s = Scene(pen, X + 1, Y + 2, 1.02, 52, INK); up, X1, Y1 = (0, 0, 1), (1, 0, 0), (0, 1, 0); m = -L / 2
    def tyre(x, y0, y1, front):
        c = circle(0, 0, R, 60)
        pts = [s.pt((x + a, y, R + b)) for y in (y0, y1) for a, b in c]
        pen.art([P(list(MultiPoint(pts).convex_hull.exterior.coords), TYRE)], lambda a, b: (a, b), .8)
        if front:
            s.face((x, y0, R), X1, up, c, wheel(True)); s.line((x, y0, R), (x, y0 - 2, R), "#C89B62", 2.2)
    y = TUBE_L / 2 + .5
    for a in AX[::-1]: tyre(m + a, y, y + TH, False)
    for a in AX[::-1]: s.line((m + a, y, R), (m + a, -y, R), GREY, TUBE * 1.0)
    b = W / 2
    for o, u, w, art in (((m, -b), X1, L, side_art(True)), ((m + L, -b), Y1, W, back_art()), ((m + L, b), (-1, 0, 0), L, side_art(False)), ((m, b), (0, -1, 0), W, front_art())):
        s.face((*o, Z), u, up, rect(w, H), art)
    z = Z + H; s.face((m, -b, z), X1, Y1, rect(L, W), top_art())
    x0, x1, c = m + C0, m + C0 + CL, CW / 2
    for k, (o, u, n) in enumerate((((x0, -c), X1, (0, 1)), ((x1, -c), Y1, (-1, 0)), ((x1, c), (-1, 0, 0), (0, -1)), ((x0, c), (0, -1, 0), (1, 0)))):
        ol, _, sl, d = cab(k); s.face((*o, z), u, (n[0] * d / sl, n[1] * d / sl, CH / sl), ol, cab_art(k))
    s.face((x0 + CF, -TW / 2, z + CH), X1, Y1, rect(TL, TW), roof_art())
    for a in AX[::-1]: tyre(m + a, -y - TH, -y, True)

if __name__ == "__main__":
    mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "rolling-car", "Minty Roller", MINT2
    mc.SUBTITLE, mc.SIZE_NOTE = "A car with turning wheels to print, cut, fold and glue", "Finished size: about 13 cm long, 7 cm wide and 7 cm tall."
    mc.build, mc.draw_model = build, draw_model
    mc.STEPS = mc.STEPS[:3] + [
        ("Body:", "fold the four sides down and glue the corners. Fold the bottom flaps in and glue on the underside, white strips outside."),
        ("Cabin:", "make it the same way and glue it on the white mark, long slope to the front."),
        ("Tubes:", "fold and glue the two axle tubes. Glue them across the white strips. They stick out 3 mm on each side."),
        ("Wheels:", "glue each wheel as a sandwich with cardboard in the middle. Make a hole in the exact centre."),
        ("Axles:", "glue a wheel on one end of a skewer. Slide the skewer through the tube, then glue on the second wheel."),
        ("Drive!", "let the glue dry well, then give the car a push."),
    ]
    mc.main()
