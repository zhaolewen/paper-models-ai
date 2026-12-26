# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Swing-wing jet, inspired by the Grumman F-14, 1:50 paper model for adults. Run: uv run make_swing_wing_jet.py"""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from papercraft import *
import pymupdf
from reportlab.pdfgen import canvas

TITLE = "Swing-Wing Jet"
TOP, BOT, NAVY, GOLD = "#8E9BA6", "#CFD5D8", "#26354E", "#E8B84A"
DARK, GLASS, NOZ, PANEL = "#2B2F33", "#3F6079", "#5D6268", "#6C7883"
ZB, ZT = 18.5, 21.5                      # the wing box: bottom and top plate, 3 mm apart
PIV, SWEEP = (216, 54.4), 48             # pivot; 20 to 68 degrees of sweep
J = 118                                  # joint between cockpit section and wing box
pieces = {}
def reg(key, pc): pieces[key] = pc.finish(); return pc

# ---- cross sections ------------------------------------------------------------
FUS = {0: (0, 0, 0, 0), 20: (5, 5, -4.8, 0), 40: (9, 9, -8, 1), 70: (12.5, 17, -9.5, 5), 94: (14, 21, -9.5, 13), 118: (15, 25, -9, 20)}
def fus(x):
    w, t, b, m = FUS[x]; d = 1.5 * w / 15
    r = [(.5*w, b), (.97*w, m-d-.55*(m-d-b)), (w, m-d), (w, m+d), (.93*w, m+d+.52*(t-m-d)), (.62*w, t)]
    return [(x, y, z) for y, z in r] + [(x, -y, z) for y, z in r[::-1]]
SPN = {118: (15, 25), 150: (15, 28), 200: (14, 27.5), 260: (12, 25), 330: (9, 22.3)}
def spn(x):
    w, t = SPN[x]; r = [(w, ZT), (.93*w, ZT+.52*(t-ZT)), (.62*w, t)]
    return [(x, y, z) for y, z in r] + [(x, -y, z) for y, z in r[::-1]]
BEL = {118: (15, -9), 165: (13, -3), 212: (9, 17)}
def bel(x):
    w, b = BEL[x]; r = [(w, ZB), (.97*w, ZB-.55*(ZB-b)), (.5*w, b)]
    return [(x, y, z) for y, z in r] + [(x, -y, z) for y, z in r[::-1]]
CAN = {70: (6.5, 0), 84: (8.6, 11.2), 100: (9, 14.2), 118: (9, 12.6), 136: (8.6, 7.6), 150: (7.5, 0)}
def can(x):
    w, h = CAN[x]; z = np.interp(x, [70, 94, 118, 150], [17, 21, 25, 28])
    r = [(w, z), (.86*w, z+.6*h), (.42*w, z+h)]
    return [(x, y, q) for y, q in r] + [(x, -y, q) for y, q in r[::-1]]
NAC = [(118, 17, 33, -7, 1, 1.5), (160, 15, 42, -10, 2, 4), (230, 14.5, 45, -10.5, 3, 7), (300, 14, 42, -9, 4, 8), (352, 14, 40, -7.5, 7.6, 7.6), (374, 17, 37, -4.5, 5.9, 5.9)]
def nac(i, s):
    x, a, b, zb, ct, cb = NAC[i]; zt = 15.5 if i == 5 else ZB
    p = [(a+ct, zt), (a, zt-ct), (a, zb+cb), (a+cb, zb), (b-cb, zb), (b, zb+cb), (b, zt-ct), (b-ct, zt)]
    return [(x + ((ZB-z)*.3 if i == 0 else 0), s*y, z) for y, z in p]

# ---- plan shapes (right-hand half) ----------------------------------------------
LE0, LE1 = (J, 33), (206, 62)
_n = unit(V(LE1[1]-LE0[1], -(LE1[0]-LE0[0])))
TI1 = tuple(np.array(LE1) + _n * 5); TI0 = (J, 33 - 5 / abs(_n[1]))
REAR = [(207.6, 62.6), (216, 65), (228, 62), (250, 55.5), (276, 50.5), (300, 45.5), (352, 42), (352, 15.5), (372, 13)]
WING = [(206, 56), (255, 190), (261, 194), (281, 195.4), (277, 47), (250, 42), (214, 42), (209, 47)]
FIN = [(296, 0), (348, 57), (381, 57), (354, 0)]
TAIL = [(298, 42), (366, 100), (379, 94), (352, 40)]
VENT = [(296, 0), (302, -9), (327, -8), (330, 0)]
mir = lambda P: [(x, -y) for x, y in P[::-1]]
def swing(p, s, a):
    a = math.radians(a); dx, dy = p[0]-PIV[0], s*p[1]-PIV[1]
    return (PIV[0]+dx*math.cos(a)+dy*math.sin(a), s*(PIV[1]+dy*math.cos(a)-dx*math.sin(a))) + tuple(p[2:])

def build():
    pieces.clear()
    # cockpit section
    xs = list(FUS); names = ["Radome tip", "Radome", "Nose", "Front cockpit", "Rear cockpit"]
    for i, n in enumerate(names):
        a, b = fus(xs[i]), fus(xs[i+1])
        if i == 0: a = [(0, 0, 0)] * 12
        reg(f"N{i+1}", strip(n, a, b, "nose" if i < 2 else "fus", ((xs[i]+xs[i+1])/2, 0, (FUS[xs[i+1]][3]+FUS[xs[i]][3])/2), rear=f"N{i+2}" if i < 4 else "K4", side="glue", h=4))
    cx = list(CAN)
    for i, n in enumerate(["Windscreen", "Canopy front", "Canopy middle", "Canopy rear", "Canopy end"]):
        z = can(cx[i])[0][2]
        reg(f"C{i+1}", strip(n, can(cx[i]), can(cx[i+1]), "canopy", ((cx[i]+cx[i+1])/2, 0, z), closed=False, rear=f"C{i+2}" if i < 3 else "", front="C4" if i == 4 else "", bottom="glue", h=3.2))
    # wing box
    t = Piece("Wing box, top plate", "decktop")
    top = [TI0, TI1] + REAR
    P = lambda q, z: (q[0], q[1], z)
    o = top + mir(top)
    if Polygon(o).exterior.is_ccw is False: o = o[::-1]
    m = t.add([P(q, ZT) for q in o])
    for s in (1, -1):
        a, b, c, d = [(q[0], s*q[1], z) for q, z in ((TI0, ZT), (TI1, ZT), (LE1, ZB), (LE0, ZB))]
        g = t.hinge(m, [a, b, c, d], (-1, 3*s, 1), a, b); t.edge_tab(g, c, d, h=5, text="to P2")
    a, b, c, d = (J, TI0[1], ZT), (J, -TI0[1], ZT), (J, -33, ZB), (J, 33, ZB)
    g = t.hinge(m, [a, b, c, d], (-1, 0, 0), a, b); t.edge_tab(g, c, d, h=5, text="to P2")
    edge = REAR[5:]                              # close the edges behind the wings
    for s in (1, -1):
        for (p1, p2), out in zip(zip(edge, edge[1:]), ((.1, 1), (1, 0), (.1, 1))):
            a, b = (p1[0], s*p1[1], ZT), (p2[0], s*p2[1], ZT)
            low = (b[0], b[1] + (s*3.4 if out[1] == 0 else 0), ZB+.2)      # mitre in the inside corner
            st = (a[0] + (3.4 if a[0] == 352 and out[1] else 0), a[1] - (s*3.4*2.5/20 if a[0] == 352 and out[1] else 0), ZB+.2)
            t.hinge(m, [a, b, low, st], (out[0], s*out[1], 0), a, b)
    a, b = (372, 13, ZT), (372, -13, ZT); t.hinge(m, [a, b, (*b[:2], ZB+.2), (*a[:2], ZB+.2)], (1, 0, 0), a, b)
    for x, y, w in ((230, 5, "spine S1-S4 (front at the wide end)"), (324, 36.5, "fin FR"), (324, -38.5, "fin FL")): t.marks.append((*m.flat(V(x, y, ZT)), w, 6, math.degrees(math.atan2(m.U[0]*0 + m.V[0], m.U[0]))))
    b2 = Piece("Wing box, bottom plate", "deckbot")
    o = [LE0, LE1] + REAR; o = o + mir(o)
    if Polygon(o).exterior.is_ccw: o = o[::-1]
    m2 = b2.add([P(q, ZB) for q in o])
    for s in (1, -1):
        for pc, f, z in ((t, m, ZT), (b2, m2, ZB)): pc.holes.append((*f.flat(V(PIV[0], s*PIV[1], z)), 2))
    for x, y, w in ((165, 4, "belly B1-B2"), (250, 29, "engine E1R-E4R"), (250, -29, "engine E1L-E4L"), (250, 0, "stand goes here")): b2.marks.append((*m2.flat(V(x, y, ZB)), w, 6, math.degrees(math.atan2(m2.V[0], m2.U[0]))))
    reg("P1", t); reg("P2", b2)
    # swinging wings
    for s, L in ((1, "R"), (-1, "L")):
        w = Piece(f"Wing, {'right' if s > 0 else 'left'}", "wing"); T = 1.2; Z = 20
        o = [(x, s*y) for x, y in WING]
        up = [P(q, Z+T) for q in (o if s > 0 else o[::-1])]
        up = up if normal([np.array(k) for k in up])[2] > 0 else up[::-1]; f = w.add(up); a, b = P(o[0], Z+T), P(o[1], Z+T); c, d = P(o[1], Z-T), P(o[0], Z-T)
        g = w.hinge(f, [a, b, c, d], (-1, 0, 0), a, b)
        h = w.hinge(g, [P(q, Z-T) for q in o], (0, 0, -1), c, d)
        for k, z in ((f, Z+T), (h, Z-T)): w.holes.append((*k.flat(V(PIV[0], s*PIV[1], z)), 2))
        w.side = s; reg(f"W{L}", w)
    # spine and belly
    sx = list(SPN)
    for i in range(4):
        reg(f"S{i+1}", strip(["Spine front", "Spine middle", "Spine rear", "Spine end"][i], spn(sx[i]), spn(sx[i+1]), "spine", ((sx[i]+sx[i+1])/2, 0, ZT), closed=False, rear=f"S{i+2}" if i < 3 else "", bottom="to P1", h=4))
    bx = list(BEL)
    for i in range(2):
        reg(f"B{i+1}", strip(["Belly front", "Belly rear"][i], bel(bx[i]), bel(bx[i+1]), "belly", ((bx[i]+bx[i+1])/2, 0, ZB), closed=False, rear="B2" if i == 0 else "", bottom="to P2", h=4))
    # engines
    for s, L in ((1, "R"), (-1, "L")):
        for i, n in enumerate(["Intake", "Engine front", "Engine middle", "Engine rear", "Nozzle"]):
            c = (np.mean(nac(i, s), axis=0) + np.mean(nac(i+1, s), axis=0)) / 2
            reg(f"E{i+1}{L}", strip(f"{n}, {'right' if s > 0 else 'left'}", nac(i, s), nac(i+1, s), "nozzle" if i == 4 else "nac", c, rear=f"E{i+2}{L}" if i < 3 else "", front=f"E4{L}" if i == 4 else "", side="glue", h=4.5))
        d = Piece(f"Intake throat, {'right' if s > 0 else 'left'}", "dark"); x = 131; e = .5
        y1, y2, z1, z2 = 16.5+e, 35.3-e, -7.4+e, ZB-e
        q = [(x, s*y1, z1), (x, s*y2, z1), (x, s*y2, z2), (x, s*y1, z2)]
        qq = q if normal([np.array(k, float) for k in q])[0] < 0 else q[::-1]
        f = d.add(qq)
        for k in range(4):
            a, b = q[k], q[(k+1) % 4]; mid = np.array([0, (a[1]+b[1])/2 - s*(y1+y2)/2, (a[2]+b[2])/2 - (z1+z2)/2])
            lip = lambda z: J + (ZB-z)*.3 + .5
            d.hinge(f, [a, b, (lip(b[2]), b[1], b[2]), (lip(a[2]), a[1], a[2])], -mid, a, b)
        reg(f"T{L}", d)
        ex = Piece(f"Exhaust disc, {'right' if s > 0 else 'left'}", "exhaust")
        q = [np.array(k, float) for k in nac(4, s)]; c = np.mean(q, axis=0); q = [c + (k-c)*.94 for k in q]
        ex.add(q if normal(q)[0] > 0 else q[::-1]); reg(f"X{L}", ex)
        # tail surfaces: two skins folded at the front edge
        for key, n, O, comp, fn, flange, side in (
            (f"F{L}", "Fin", FIN, "fin", lambda x, z: (x, s*(32.5+z*.09), ZT+z), "to P1", (0, 1, 0)),
            (f"H{L}", "Tailplane", TAIL, "tail", lambda x, y: (x, s*y, 5.5), "to engine", (0, 0, 1)),
            (f"V{L}", "Belly fin", VENT, "fin2", lambda x, z: (x, s*(31-z*.15), -9+z), "to engine", (0, 1, 0))):
            pc = Piece(f"{n}, {'right' if s > 0 else 'left'}", comp); q = [fn(*k) for k in O]
            nn = normal([np.array(k, float) for k in q])
            f = pc.add(q if np.dot(nn, side) > 0 else q[::-1]); g = pc.hinge(f, q, -V(*side), q[0], q[1])
            for k in (f, g): pc.edge_tab(k, q[3], q[0], h=4 if comp != "fin2" else 3, text=flange)
            reg(key, pc)
    # stand
    A = [(225, -12.5, ZB), (265, -12.5, ZB), (265, 12.5, ZB), (225, 12.5, ZB)]; B = [(212, -16, -72), (278, -16, -72), (278, 16, -72), (212, 16, -72)]
    reg("Z1", strip("Stand post", A, B, "stand", (245, 0, -20), rear="to Z2", front="to Z3", side="glue", h=6))
    b = Piece("Stand base", "base"); b.add([(180, -42, -72), (310, -42, -72), (310, 42, -72), (180, 42, -72)]); reg("Z2", b)
    b = Piece("Stand top", "stand"); b.add([(k[0], k[1], ZB) for k in A]); reg("Z3", b)
    # cardboard skeleton
    def card(key, name, shape, holes=(), copies=1):
        pc = Piece(name, "card"); pc.board = True
        q = list(shape.exterior.coords)[:-1]; q = q if shape.exterior.is_ccw else q[::-1]
        f = pc.add([(x, y, 0) for x, y in q])
        for x, y in holes: pc.holes.append((*f.flat(V(x, y, 0)), 2))
        pc.copies = copies; reg(key, pc)
    for i, x in enumerate((40, 70, 94, 118)):
        card(f"K{i+1}", ("Former", "Former", "Former", "Bulkhead")[i], Polygon([(y, z) for _, y, z in fus(x)]).buffer(-.8 if x < 118 else -.4, join_style=2))
    for i in (1, 2, 3):
        card(f"K{i+4}", "Engine former", Polygon([(y, z) for _, y, z in nac(i, 1)]).buffer(-.8, join_style=2), copies=2)
    full = Polygon(top + mir(top))
    outer = full.buffer(-5, join_style=2).union(full.buffer(-.5, join_style=2).intersection(box(306, -99, 400, 99)))
    moved = [Polygon([swing((x, s*y), s, a) for x, y in WING]) for s in (1, -1) for a in range(-1, 50)]
    swept = unary_union(moved)
    free = outer.difference(swept.buffer(2)).buffer(-3).buffer(3).difference(box(249.5, -99, 252, 99)).simplify(.4)
    fr = sorted(_parts(free), key=lambda g: -g.area)[:2]; fr.sort(key=lambda g: g.centroid.x)
    global SPACERS; SPACERS = fr
    for a in range(0, 49):                     # wings must never touch each other or the spacers
        w1, w2 = (Polygon([swing((x, s*y), s, a) for x, y in WING]) for s in (1, -1))
        assert w1.distance(w2) > 4 and all(g.distance(w1) > 1.5 for g in fr), a
    card("K8", "Front spacer", fr[0], copies=3); card("K9", "Rear spacer", fr[1], copies=3)
    core = Polygon(WING).buffer(-1.6, join_style=2).intersection(box(0, 0, 268, 300))
    card("K10", "Wing core", core, holes=[PIV], copies=4)
    fin = Polygon(FIN).buffer(-2.5, join_style=2); card("K11", "Fin core", fin, copies=2)
    tl = Polygon(TAIL).buffer(-2.5, join_style=2); card("K12", "Tailplane core", tl, copies=2)
    paint()

from papercraft import _parts

def star(cx, cy, r, turn=0):
    return [(cx + (r if i % 2 == 0 else r*.4)*math.cos(math.pi*i/5+turn), cy + (r if i % 2 == 0 else r*.4)*math.sin(math.pi*i/5+turn)) for i in range(10)]
def disc(cx, cy, r): return [(cx+r*math.cos(k*math.pi/18), cy+r*math.sin(k*math.pi/18)) for k in range(36)]
def R(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def paint():
    base = dict(nose=DARK, canopy=GLASS, dark="#1D2023", exhaust="#1D2023", nozzle=NOZ, stand=NAVY, base=NAVY, card="#EFE6D2", fin=NAVY, deckbot=BOT, belly=BOT)
    ln = lambda *p: dict(pts=list(p), closed=False)
    M = {}
    M["nose"] = [("side", dict(pts=R(37, -20, 41, 30), fill=GOLD, stroke=None))]
    M["fus"] = [("side", dict(pts=R(0, -30, 130, 2), fill=BOT, stroke=None)), ("side", ln((40, 2), (118, 2)))]
    M["fus"] += [("side", ln((x, -20), (x, 40))) for x in (52, 82, 106)] + [("side", dict(pts=R(56, -1, 66, 5), w=.15)), ("side", dict(pts=R(86, 5, 92, 9), fill=DARK, stroke=None)), ("side", dict(pts=star(110, 9, 4, math.pi/2), fill=GOLD, w=.1))]
    M["fus"] += [("top", dict(pts=[(40, -5.5), (70, -9), (70, 9), (40, 5.5)], fill=DARK, stroke=None))]
    M["canopy"] = [(v, dict(pts=R(x-w/2, -40, x+w/2, 60), fill=TOP, stroke=None)) for v in ("side", "top") for x, w in ((84, 1.6), (101, 1.2), (129, 2))]
    M["canopy"] += [("side", dict(pts=[(70, 16.2), (94, 20.2), (118, 24.2), (150, 27.2), (150, 29), (118, 26.3), (94, 22.3), (70, 18.2)], fill=TOP, stroke=None))]
    M["spine"] = [("top", ln((x, -30), (x, 30))) for x in (134, 176, 230, 290)] + [("top", ln((118, y), (330, y*.55))) for y in (-4, 4)] + [("side", ln((118, 23), (330, 21.9)))]
    M["belly"] = [("bot", ln((x, -30), (x, 30))) for x in (140, 185)]
    M["decktop"] = []
    for s in (1, -1):
        y = lambda *q: [(a, s*b) for a, b in q]
        M["decktop"] += [("top", ln(*y((150, 16), (150, 39)))), ("top", ln(*y((178, 16), (178, 48)))), ("top", dict(pts=y((126, 18), (146, 18), (146, 32), (126, 27)), fill=PANEL)),
            ("top", ln(*y((205, 15), (205, 56)))), ("top", ln(*y((290, 24), (352, 24)))), ("top", ln(*y((240, 14), (240, 58)))), ("top", ln(*y((284, 12), (284, 48)))),
            ("top", ln(*y((330, 10), (330, 43)))), ("top", dict(pts=y((296, 31.2), (354, 31.2), (354, 33.8), (296, 33.8)))),
            ("top", dict(pts=y(*[(x, w) for x, w in ((118, 14.4), (150, 14.4), (200, 13.4), (260, 11.4), (330, 8.4), (330, 0), (118, 0))])))]
    M["deckbot"] = []
    for s in (1, -1):
        y = lambda *q: [(a, s*b) for a, b in q]
        n = [(NAC[i][0], NAC[i][1]+NAC[i][4]+.6) for i in range(5)] + [(NAC[i][0], NAC[i][2]-NAC[i][4]-.6) for i in range(4, -1, -1)]
        M["deckbot"] += [("bot", dict(pts=y(*n))), ("bot", dict(pts=y((118, 14.4), (165, 12.4), (212, 8.4), (212, 0), (118, 0)))), ("bot", ln(*y((240, 46), (240, 58)))),]
    M["nac"] = [("side", dict(pts=R(100, -30, 360, 3), fill=BOT, stroke=None)), ("side", ln((118, 3), (352, 3)))] + [(v, ln((x, -60), (x, 60))) for v in ("side", "bot") for x in (140, 190, 212, 262, 280, 326)]
    M["nac"] += [("side", dict(pts=R(236, 6, 256, 12), w=.15)), ("bot", dict(pts=R(268, -32, 296, -24), w=.15)), ("bot", dict(pts=R(268, 24, 296, 32), w=.15))]
    M["nozzle"] = [(v, dict(pts=[(x, -60), (x, 60)], closed=False, stroke=DARK, w=.5)) for v in ("side", "top", "bot") for x in (356, 366)]
    lead = lambda y, d: 206 + (y-56)*49/134 + d
    M["wing"] = []
    for s in (1, -1):
        y = lambda *q: [(a, s*b) for a, b in q]
        for v in ("top", "bot"):
            M["wing"] += [(v, ln(*y((lead(66, 8), 66), (lead(188, 5), 188)))), (v, ln(*y((260, 66), (269, 186)))), (v, ln(*y((lead(66, 0), 66), (277.6, 66)))), (v, ln(*y((lead(188, 0), 188), (281, 188))))]
            M["wing"] += [(v, ln(*y((260+(q-66)*.075, q), (281, q)))) for q in (92, 122, 154)] + [(v, ln(*y((lead(q, 0), q), (lead(q, 7), q)))) for q in (98, 128, 158)]
            M["wing"] += [(v, dict(pts=y(*disc(247, 128, 9)), fill=NAVY, w=.2)), (v, dict(pts=y(*star(247, 128, 8, math.pi)), fill=GOLD, stroke=None))]
        M["wing"] += [("top", dict(pts=y((277.4, 60), (281.2, 190), (279.7, 190), (275.9, 60)), fill=PANEL, stroke=None))]
    M["fin"] = [("side", dict(pts=[(290, 71.5), (400, 71.5), (400, 76), (290, 76)], fill=GOLD, stroke=None)), ("side", dict(pts=star(343, 53, 10, math.pi/2), fill=GOLD, w=.15)), ("side", dict(pts=[(357, 24), (372, 68)], closed=False, stroke=GOLD, w=.3)), ("side", dict(pts=R(290, ZT, 360, ZT+5), fill=TOP, stroke=None))]
    M["tail"] = []
    for s in (1, -1):
        y = lambda *q: [(a, s*b) for a, b in q]
        M["tail"] += [(v, ln(*y((lead2, 50), (352, 50)))) for v in ("top", "bot") for lead2 in (308,)] + [(v, ln(*y((312, 50), (364, 95)))) for v in ("top", "bot")] + [(v, ln(*y((345, 50), (368, 92)))) for v in ("top", "bot")]
    M["fin2"] = []
    for pc in pieces.values():
        for f in pc.faces:
            f.art = []; f.fill = base.get(pc.comp) or (BOT if f.n[2] < -.3 else TOP)
            for v, kw in M.get(pc.comp, []): mark(f, v, **kw)
            if pc.comp == "base":
                mark(f, "top", R(184, -38, 306, 38), stroke=GOLD, w=.5); mark(f, "top", R(212, -16, 278, 16), fill="#FFFFFF")
                mark(f, "top", star(196, 0, 8, math.pi), fill=GOLD); mark(f, "top", star(294, 0, 8, 0), fill=GOLD)

NOSE = [f"N{i}" for i in range(1, 6)]; CANO = [f"C{i}" for i in range(1, 6)]
BOX = ["P1", "P2"]; WINGS = ["WL", "WR"]; SPINE = [f"S{i}" for i in range(1, 5)]; BELLY = ["B1", "B2"]
ENG = [f"{e}{s}" for s in "LR" for e in ("E1", "E2", "E3", "E4", "E5", "T", "X")]
TAILS = ["FL", "FR", "HL", "HR", "VL", "VR"]; STAND = ["Z1", "Z2", "Z3"]
def items(keys, sweep=0, old=()):
    out = []
    for k in list(old) + list(keys):
        pc = pieces[k]
        tf = (lambda p, s=pc.side: np.array(swing(tuple(p), s, sweep))) if k in WINGS else (lambda p: p)
        out.append((pc, tf, k in old))
    return out

MATERIALS = ["Paper: 160 g A4, smooth, for the numbered parts", "Card: 1 mm grey board, about 3 A4 sheets, for the K parts.",
    "Print the last page 4 times to get enough copies of them", "Craft knife, steel ruler, cutting mat; an empty ballpoint", "or a blunt knife to score the folds", "White glue (thin layer) and a toothpick to spread it",
    "Tweezers, a 2 mm drill or awl, and 2 round toothpicks", "Felt pen or pencil in grey to colour the white cut edges"]
STEPS = [
    ("Wings", ["WL", "WR"], [], 0, (35, 32), "Glue 2 layers of core K10 together for each wing (flip one pair over). Lay the core in the skin with the pivot holes lined up, wrap the skin round it and glue it, pressing the back and tip edges flat. Drill the 2 mm pivot hole through everything."),
    ("Wing box", ["P1", "P2"], ["WL", "WR"], 0, (35, 40), "Glue 3 layers each of spacers K8 and K9, then glue them inside P2: centred, K8 5 mm behind the front edge and 1 cm in from the sloping edges, K9 level with the back. Put a toothpick through each pivot, slide the wings on WITHOUT glue and test the swing. Glue P1 on top, fix the toothpick ends with a drop of glue and cut them flush."),
    ("Engines", ENG, BOX + WINGS, 0, (40, -35), "Each side: join E1, E2, E3 and E4 with formers K5, K6 and K7 just behind the joints, seams at the top. Fold the intake throat T into a tray, printed side inside, and glue it in E1. Glue exhaust disc X into E5 at its wide end, then E5 to E4. Glue the engines on the outlines under P2, intakes level with the front."),
    ("Nose and cockpit", NOSE, BOX + WINGS + ENG, 0, (35, 24), "Roll N1 into a cone. Join N1 to N5 in order, seams at the bottom, with formers K1 (behind N2), K2 (N3) and K3 (N4). Close N5 with bulkhead K4. Glue K4 against the front of the wing box, in the middle, checking from above and from the side that the nose is straight."),
    ("Spine and belly", SPINE + BELLY, BOX + WINGS + ENG + NOSE, 0, (35, 34), "Join S1 to S4 and glue the spine along the outline on top, tight against K4. Join B1 and B2 and glue them underneath, between the intakes."),
    ("Canopy", CANO, BOX + WINGS + ENG + NOSE + SPINE, 0, (35, 28), "Join C1 to C5. Fold the lower flaps in and glue the canopy over the joint between the nose and the spine: it hides the seam. A coat of gloss varnish makes it look like glass."),
    ("Tail", TAILS, BOX + WINGS + ENG + NOSE + SPINE + CANO + BELLY, 48, (140, 28), "Fold each tail part along its front edge around its core (K11 fins, K12 tailplanes; the small belly fins have none). Spread the root flaps and glue: fins on the two lines on top, leaning slightly outwards; tailplanes flat on the outer sides of E4, 13 mm below the wing box, back ends level with the end of E4; belly fins under the engines, back ends 2 cm in front of the nozzles."),
    ("Stand", STAND, NOSE + BOX + WINGS + ENG + SPINE + CANO + BELLY + TAILS, 0, (35, 14), "Fold post Z1, close it with Z3 and glue it on base Z2 (put 2 layers of card under the base). The post slides between the engines, so the jet lifts off. If it feels loose, wrap a strip of paper round the top of the post."),
]
GROUPS = [("Nose, cockpit and canopy", NOSE + CANO), ("Wing box", ["P1"]), ("Wing box", ["P2"]), ("Swinging wings", WINGS), ("Spine and belly", SPINE + BELLY),
    ("Engines", ENG), ("Tail and stand", TAILS + STAND), ("Cardboard skeleton: glue this page on 1 mm card, then cut", [f"K{i}" for i in range(1, 13)])]

def wrap(c, s, font, size, width):
    out, line = [], ""
    for w in s.split():
        if c.stringWidth(line + w, font, size) / mm > width: out.append(line); line = ""
        line += w + " "
    return out + [line]

def text(c, x, y, s, size=9, font="Helvetica", col="#22282D", align="l"):
    c.setFillColorRGB(*rgb(col)); c.setFont(font, size)
    (c.drawString if align == "l" else c.drawCentredString if align == "c" else c.drawRightString)(x*mm, y*mm, s)

def picture(c, its, view, x, y, w, h, colour, px=10):
    im, a, b = render(its, *view, w, colour=colour, px=px); k = min(w/a, h/b)
    place_image(c, im, x + (w-a*k)/2, y + (h-b*k)/2, a*k, b*k)

def main():
    build(); order = []
    for k, pc in pieces.items():
        n = getattr(pc, "copies", "") or 1
        pc.label = f"{k}  {pc.name}" + (f"  - card, cut {n}" if pc.board else "")
    plates = []
    for title, keys in GROUPS:
        ps = sorted((pieces[k] for k in keys), key=lambda p: -p.shape.envelope.area)
        plates += [(title, pg) for pg in pack(ps)]
    total = 3 + len(plates); every = NOSE + CANO + BOX + WINGS + SPINE + BELLY + ENG + TAILS
    for colour, tag in ((True, "coloured"), (False, "to-colour-in")):
        out = HERE / f"swing-wing-jet-{tag}.pdf"; c = canvas.Canvas(str(out), pagesize=(PW*mm, PH*mm)); c.setTitle(f"{TITLE} ({tag})")
        acc = NAVY if colour else "#000000"
        picture(c, items(every + STAND), (35, 24), 112, 62, 178, 118, colour, 9)
        text(c, 14, 188, TITLE, 28, "Helvetica-Bold", acc)
        text(c, 14, 180, "1:50 paper model with moving wings, for adults", 12); text(c, 14, 174.5, "Inspired by the Grumman F-14 Tomcat. Not made or approved by its maker.", 8); text(c, 287, 201, cover_line(HERE), 8, align="r")
        text(c, 201, 58, "Wings forward (20 degrees)", 8, align="c")
        picture(c, items(every, 48), (35, 50), 212, 12, 76, 46, colour, 14); text(c, 250, 8.5, "Wings swept (68 degrees)", 8, align="c")
        y = 168; text(c, 14, y, "Size", 11, "Helvetica-Bold", acc); y -= 5.5
        for l in ("38 cm long. Wingspan 39 cm forward, 23 cm swept.", f"{len(pieces)} different parts on {len(plates)} pages."): text(c, 14, y, l); y -= 4.8
        y -= 4; text(c, 14, y, "You need", 11, "Helvetica-Bold", acc); y -= 5.5
        for l in MATERIALS: text(c, 14, y, l); y -= 4.8
        y -= 4; text(c, 14, y, "Before you start", 11, "Helvetica-Bold", acc); y -= 5.5
        tips = ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."] + ([] if colour else ["Colour the parts before cutting."]) + ["Score every fold before cutting out. Dashed lines fold back, dotted lines fold forward.",
            "Part numbers: N nose, C canopy, W wings, P wing box, S spine, B belly, E engines, F fins, H tailplanes, V belly fins, Z stand, K card. L and R are the pilot's left and right.",
            "The number on a flap names the part it goes into. Fold and test without glue first."]
        for l in tips:
            for j, q in enumerate(wrap(c, l, "Helvetica", 9, 92)): text(c, 14 if j else 14, y, q); y -= 4.5
            y -= 1.2
        c.setLineWidth(.28*mm); c.line(118*mm, 24*mm, 132*mm, 24*mm); text(c, 135, 23, "cut")
        c.saveState(); c.setLineWidth(.2*mm); c.setDash([1.5*mm, 1*mm]); c.line(118*mm, 18*mm, 132*mm, 18*mm); c.setLineWidth(.4*mm); c.setDash([.4*mm, .9*mm]); c.line(118*mm, 12*mm, 132*mm, 12*mm); c.restoreState()
        text(c, 135, 17, "fold back"); text(c, 135, 11, "fold forward")
        c.setFillGray(.9); c.rect(162*mm, 22*mm, 10*mm, 5*mm, stroke=0, fill=1); text(c, 175, 23, "glue flap")
        c.setFillGray(1); c.circle(167*mm, 18*mm, 1*mm, fill=1); text(c, 175, 17, "2 mm pivot hole")
        c.showPage()
        for p in (0, 1):
            text(c, 10, 201, f"{TITLE}   {p+2}/{total}   Building steps", 11, "Helvetica-Bold", acc)
            for i in range(4):
                h, new, old, sw, view, words = STEPS[p*4+i]; x, y = 10 + 141*(i % 2), 104 - 96*(i // 2)
                c.setStrokeGray(.75); c.setLineWidth(.2*mm); c.roundRect(x*mm, y*mm, 136*mm, 92*mm, 2*mm)
                text(c, x+4, y+84, f"{p*4+i+1}  {h}", 13, "Helvetica-Bold", acc)
                ls = wrap(c, words, "Helvetica", 8.2, 127)
                for j, l in enumerate(ls): text(c, x+4, y+79-j*3.9, l, 8.2)
                picture(c, items(new, sw, old), view, x+8, y+2, 120, 77-3.9*len(ls), colour, 10)
            c.showPage()
        for n, (title, pg) in enumerate(plates, 4):
            text(c, 8, PH-8.5, f"{TITLE}   {n}/{total}   {title}", 10, "Helvetica-Bold")
            c.setStrokeGray(0); c.setLineWidth(.3*mm); c.line((PW-60)*mm, (PH-7)*mm, (PW-10)*mm, (PH-7)*mm)
            for q in (PW-60, PW-10): c.line(q*mm, (PH-8.3)*mm, q*mm, (PH-5.7)*mm)
            text(c, PW-62, PH-8, "This line must be 5 cm:", 7, align="r")
            for pc, a, dx, dy, lab, t in sorted(pg, key=lambda q: not q[0].cuts):
                c.saveState(); c.translate(dx*mm, dy*mm); c.saveState(); c.rotate(a); draw_piece(c, pc, colour); c.restoreState()
                text(c, lab.bounds[0]+.5, lab.bounds[1]+.8, pc.label, 6.5, "Helvetica-Bold"); c.restoreState()
            c.showPage()
        c.save()
        if colour: cover(out, HERE)
        d = HERE / f"png-{tag}"; d.mkdir(exist_ok=True)
        for o in d.glob("*.png"): o.unlink()
        for i, g in enumerate(pymupdf.open(out), 1):
            q = g.get_pixmap(dpi=300); q.set_dpi(300, 300); q.save(d / f"page-{i:02d}.png")
        print(out.name, total, "pages,", len(pieces), "parts; all fit, overlap and wing-swing checks passed")

if __name__ == "__main__":
    main()
