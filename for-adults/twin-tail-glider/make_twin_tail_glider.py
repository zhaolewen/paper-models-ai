# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Twin-tailed jet glider, inspired by the Grumman F-14, 1:50, of 100 g paper only. Run: uv run make_twin_tail_glider.py
The deck is a sandwich: wings, wing beam, tailplane and the feet of the fins are glued between two flat sheets.
Uses the tools and page layout of the Double-Deck Glider."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "double-deck-glider"), str(HERE.parent / "shared")]
import make_double_deck_glider as m
from make_double_deck_glider import *
HERE = Path(__file__).resolve().parent

TOP, BOT, NAVY, GOLD, DARK, GLASS, NOZ, PANEL = "#8E9BA6", "#CFD5D8", "#26354E", "#E8B84A", "#2B2F33", "#3F6079", "#5D6268", "#6C7883"
m.PAPER, m.GSM = 100, 100e-6
ZD, DIH, LAYERS, LIFT = 20., 3., 10, 4.              # deck height, upward angle of each half, layers in the beam, elevator bend in mm
# ---- body: x, half width, top, bottom, height of the widest point, flat bottom (1) or round (0) ----
SEC = [(0, 0, 0, 0, 0, 0), (25, 5.8, 5.6, -5.6, -.2, 0), (72, 12.6, 17.5, -9.5, 5, 0), (104, 14.4, 38, -9.5, 11, 0), (150, 14, 31, ZD+.4, 24, 1), (335, 8, 24, ZD+.4, 22, 1)]
def sec(i):
    x, w, t, b, c, k = SEC[i]; R = []
    for j in range(4):
        a = math.radians(11.25+22.5*j); e = (w*math.cos(a), c-(c-b)*math.sin(a)); q = [(w, b+.55*(c-b)), (w, b+.25*(c-b)), (.8*w, b), (.3*w, b)][j]
        R.append((e[0]*(1-k)+q[0]*k, e[1]*(1-k)+q[1]*k))
    R = R[::-1] + [(w*math.cos(math.radians(11.25+22.5*j)), c+(t-c)*math.sin(math.radians(11.25+22.5*j))) for j in range(4)]
    return [(x, y, z) for y, z in R] + [(x, -y, z) for y, z in R[::-1]]
def ring(x, gap):
    i = next(i for i in range(len(SEC)-1) if x <= SEC[i+1][0]); t = (x-SEC[i][0])/(SEC[i+1][0]-SEC[i][0])
    P = [np.array(a, float)*(1-t)+np.array(b, float)*t for a, b in zip(sec(i), sec(i+1))]; c = np.mean(P, axis=0); w, h = max(q[1] for q in P), np.ptp([q[2] for q in P])/2
    return [(x, q[1]*(1-gap/w), c[2]+(q[2]-c[2])*(1-gap/h)) for q in P]
# ---- deck, wing, tail (right half) ------------------------------------------------
NW, NX = 14.9, 150                                    # notch for the body
DECK = [(118, NW), (118, 33), (206, 62), (216, 64), (228, 62), (250, 55.5), (276, 50.5), (300, 45.5), (352, 42), (352, 15.5), (372, 13), (372, 0), (NX, 0), (NX, NW)]
Y0, YT, B0, B1, ARM = 20, 195, 234, 248, 105
def wing(y): return 193+(y-Y0)*64/175, np.interp(y, [Y0, YT], [84, 24])
def hgt(y): return np.interp(y, [Y0, YT], [2.2, 1.2])
def wpt(y, f, up=0): x, c = wing(y); return (x+f*c, y, ZD+(hgt(y) if up else 0))
TAILX = [(292, 0), (298, 42), (366, 100), (379, 94), (352, 40), (346, 0)]
FY, FIN = 32.5, [(296, 0), (348, 57), (381, 57), (354, 0)]
FX0, FX1 = 310, 338
finp = lambda x, z, s: (x, s*(FY+z*.09), ZD+.4+z)
NAC = [(118, 17, 33, -7, 1.5), (232, 14.5, 45, -10.5, 7), (374, 17, 37, -4.5, 6)]
def nac(i, s):
    x, a, b, zb, c = NAC[i]
    return [(x+((ZD-z)*.3 if i == 0 else 0), s*y, z) for y, z in ((a, ZD), (a, zb+c), (a+c, zb), (b-c, zb), (b, zb+c), (b, ZD))]
side = lambda p, s: (p[0], s*p[1], p[2])

def sheet(name, comp, outline, zf, cuts, up):
    """a flat sheet in two halves, joined along the middle line; it may curve gently along x (no folds)"""
    pc = Piece(name, comp); mid = None
    for s in (1, -1):
        prev = None
        for x0, x1 in zip(cuts, cuts[1:]):
            g = Polygon(outline).intersection(box(x0, -1, x1, 300)); q = list(g.exterior.coords)[:-1]; q = [(x, s*y, zf(x)) for x, y in q]
            if s < 0 and prev is None:                # hinge on the right half along the middle line
                a, b = mid; prev = pc.hinge(pc.faces[0], q, (0, 0, up), a, b); continue
            if prev is None:
                prev = pc.add(q if normal([np.array(t) for t in q])[2]*up > 0 else q[::-1]); on = sorted([t for t in q if abs(t[1]) < 1e-6]); mid = (on[0], on[-1]); continue
            on = sorted([t for t in q if abs(t[0]-x0) < 1e-6], key=lambda t: t[1]); prev = pc.hinge(prev, q, (0, 0, up), on[0], on[-1])
    for f in pc.faces: f.soft += pc.folds + pc.valleys
    pc.folds, pc.valleys = [], []
    for x0, x1 in zip(cuts, cuts[1:]):
        f = next(f for f in pc.faces if min(t[0] for t in f.p3) >= x0-1e-6 and max(t[0] for t in f.p3) <= x1+1e-6); on = sorted([tuple(t) for t in f.p3 if abs(t[1]) < 1e-6])
        (pc.valleys if up > 0 else pc.folds).append((f.flat(V(*on[0])), f.flat(V(*on[-1]))))
    return pc
def at(pc, P):
    f = next(f for f in pc.faces if Polygon([(t[0], t[1]) for t in f.p3]).buffer(1e-6).contains(Point(P[0], P[1])))
    return f.flat(V(P[0], P[1], np.dot(f.n, f.p3[0])/f.n[2] - (f.n[0]*P[0]+f.n[1]*P[1])/f.n[2]))

def build():
    pieces.clear(); where.clear(); SHOW.clear()
    for i, n in enumerate(["Nose tip", "Nose", "Front cockpit", "Rear cockpit", "Back"]):
        a = [(0, 0, 0)]*16 if i == 0 else sec(i); c = ((SEC[i][0]+SEC[i+1][0])/2, 0, (SEC[i][4]+SEC[i+1][4])/2 + (.5 if i > 2 else 0))
        reg(f"A{i+1}", rolled(strip(n, a, sec(i+1), "nose" if i < 2 else "fus", c, front="A1" if i == 1 else "", side=FRONT, h=5), 5 if i < 2 else 7))
    for k, a, b, fr, re, n in ((1, 72, 82, "A2", "", "nose to A3"), (2, 94, 104, "", "A4", "A3 to A4"), (3, 139, 150, "", "A5", "A4 to A5")):
        reg(f"J{k}", rolled(strip(f"Joiner, {n}", ring(a, .35), ring(b, .35), "joint", ((a+b)/2, 0, np.mean([q[2] for q in ring((a+b)/2, .3)])), front=fr, rear=re, side=FRONT, h=5.5), 6))
    zt = lambda x: float(np.interp(x, [118, 195, 214, 232, 280, 372], [ZD+.2, ZD+.2, ZD+2.4, ZD+2.2, ZD+.3, ZD+.3]))
    p1 = sheet("Deck, top", "decktop", DECK, zt, [118, 195, 214, 232, 280, 372], 1)
    for s in (1, -1): p1.cuts.append([at(p1, (x, s*(FY+d))) for x, d in ((FX0-.4, -.45), (FX1+.4, -.45), (FX1+.4, .45), (FX0-.4, .45))])
    reg("P1", p1)
    p2 = sheet("Deck, bottom", "deckbot", DECK, lambda x: ZD, [118, 372], -1)
    for f in p2.faces: s = 1 if max(t[1] for t in f.p3) > 1 else -1; p2.edge_tab(f, (118, s*NW, ZD), (NX, s*NW, ZD), h=7, text="to A4")
    reg("P2", p2)
    for s, L in ((1, "R"), (-1, "L")):
        word = "right" if s > 0 else "left"
        A, B = ([side(wpt(y, *p), s) for p in ((1, 0), (0, 0), (.25, 1), (1, 0))] for y in (Y0, YT))
        reg(f"W{L}", strip(f"Wing, {word}", A, B, "wing", side((wing(90)[0]+15, 90, ZD+.8), s), closed=False, side="back edge"))
        for i in (0, 1):
            c = tuple((np.mean(nac(i, s), axis=0)+np.mean(nac(i+1, s), axis=0))/2 + V(0, 0, 4))
            reg(f"E{i+1}{L}", strip(f"Engine, {('front', 'back')[i]} {word}", nac(i, s), nac(i+1, s), "nac", c, closed=False, rear=f"E2{L}" if i == 0 else "", bottom="to P2", h=6))
        F = [finp(x, z, s) for x, z in FIN]; pc = Piece(f"Fin, {word}", "fin"); nn = normal([V(*t) for t in F])
        f = pc.add(F if nn[1]*s > 0 else F[::-1]); g = pc.hinge(f, F, (0, -s, 0), F[0], F[1])
        for t in (f, g): pc.edge_tab(t, F[3], F[0], h=6, text="to P1")
        reg(f"F{L}", pc)
        o = Polygon(FIN); q = o.buffer(-2.5, join_style=2).union(Polygon([(FX0, 0), (FX0+2, 5), (FX1+2, 5), (FX1, 0)])); q = q.union(Polygon([(FX0, 0), (FX1, 0), (FX1-2, -6), (FX0+2, -6)])).simplify(.02)
        assert q.geom_type == "Polygon"
        for k in (0, 1):
            n = f"C{2+k+(2 if s < 0 else 0)}"; pc, to = flat(n, f"Fin core, {word}, layer {k+1}", list(q.exterior.coords)[:-1], q.centroid.x, **{"folds" if k == 0 else "valleys": [((FX0, 0), (FX1, 0))]})
            foot(pc, to, (FX0+FX1)/2, -3.7)
        cp = SHOW[f"core{L}"] = Piece("core", "spar"); cp.add([finp(x, z, s) for x, z in list(o.buffer(-2.5, join_style=2).exterior.coords)[:-1]]); cp.add(cp.faces[0].p3[::-1])
    for key, nm, up, z in (("H1", "Tailplane, top skin", 1, ZD+.3), ("H2", "Tailplane, bottom skin", -1, ZD+.05)):
        h = Piece(nm, "hstab"); r = [(x, y, z) for x, y in TAILX]; l = [(x, -y, z) for x, y in TAILX]
        f = h.add(r if normal([V(*t) for t in r])[2]*up > 0 else r[::-1]); g = h.hinge(f, l, (0, 0, up), r[0], r[-1])
        for f in h.faces: f.soft = []
        ln = [(f.flat(V(292, 0, z)), f.flat(V(346, 0, z)))]; h.folds, h.valleys = ([], ln) if up > 0 else (ln, []); reg(key, h)
    core = Polygon(TAILX + [(x, -y) for x, y in TAILX[::-1]]).buffer(-2.5, join_style=2); c = core.intersection(LineString([(0, 0), (900, 0)])).coords
    flat("C1", "Tailplane core", list(core.exterior.coords)[:-1], core.centroid.x, folds=[tuple(c)])
    H = B1-B0; pc, to = flat("K", f"Wing beam: fold into {LAYERS} layers and glue", R(-ARM, 0, ARM, H*LAYERS), (B0+B1)/2, (), 1, [((-ARM, k*H), (ARM, k*H)) for k in range(1, LAYERS, 2)], [((-ARM, k*H), (ARM, k*H)) for k in range(2, LAYERS, 2)])
    pc.lines = [to([(0, 0), (0, H)])]
    SHOW["beam"] = chain("beam", "spar", [[(B0, y, ZD+1.3), (B1, y, ZD+1.3), (B1, y+ARM, ZD+1.3), (B0, y+ARM, ZD+1.3)] for y in (-ARM, 0)], [(0, 0, 1)]*2).finish()
    for s, L in ((1, "R"), (-1, "L")): SHOW[f"low{L}"] = chain("lower side", "spar", [[side(wpt(y, f), s) for y, f in ((Y0, 0), (Y0, 1), (YT, 1), (YT, 0))]], [(0, 0, 1)]).finish()
    o = DECK[:-2]; g = [(x, y, ZD) for x, y in DECK]
    for s in (1, -1): cp = SHOW[f"floor{s}"] = Piece("floor", "spar"); q = [side(p, s) for p in g]; cp.add(q if normal([V(*t) for t in q])[2] > 0 else q[::-1]); cp.finish()
def foot(pc, to, x, z):
    a, b = to([(x-5, z), (x+5, z)]); up = to([(x, z+5)])[0]; t = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])); pc.marks.append(((a[0]+b[0])/2, (a[1]+b[1])/2, "glue on H1", 5, t))

def balance():
    z = lambda y: ZD+y*math.tan(math.radians(DIH)); no = lambda t: 0.; cam = lambda t: float(np.interp(t, [0, .25, 1], [0, .012, 0]))
    up = LIFT/12*.5                                  # bending the last 12 mm of the tailplane works like turning part of it
    D = [(0, 118, 254), (13, 118, 254), (15.5, 118, 234), (33, 118, 234), (44, 151.4, 200.6), (46.5, 159, 118), (61.9, 205.7, 71.3)]; D = [(y, x, c, z(y), 0, no) for y, x, c in D]
    W = [(y, wing(y)[0], wing(y)[1], z(y), 0, cam) for y in (62, 110, YT)]
    T = [(y, np.interp(y, [42, 100], [298, 366]), np.interp(y, [40, 94, 100], [352, 379, 377])-np.interp(y, [42, 100], [298, 366]), z(y), -math.degrees(up), no) for y in (46.5, 70, 98)]
    A = lambda P: sum((b[0]-a[0])*(a[2]+b[2])/2 for a, b in zip(P, P[1:])); I = lambda P: sum((b[0]-a[0])*(a[2]**2+b[2]**2)/2 for a, b in zip(P, P[1:]))
    S = 2*(A(D)+A(W)); mac = 2*(I(D)+I(W))/S; ar = lambda i: Polygon([(q[1], q[2]) for q in sec(i)]).area if i else 0
    vol = sum((SEC[i+1][0]-SEC[i][0])*(ar(i)+ar(i+1))/2 for i in range(4))
    M, xm = m.mass(); BAL.update(flight.glider([D, W], [T], S, mac, M, xm, 17, 2*.87*vol/S, .08, .4)); return BAL

def paint():
    xb = BAL["xcg"]; k_ = lambda *p, w=.2: dict(pts=list(p), closed=False, w=w, stroke="#000000"); ln = lambda *p, w=.15: dict(pts=list(p), closed=False, w=w)
    fl = lambda v, p, c: (v, dict(pts=p, fill=c, stroke=None))
    st = lambda cx, cy, r, t=math.pi/2: [(cx+(r if i % 2 == 0 else r*.4)*math.cos(math.pi*i/5+t), cy+(r if i % 2 == 0 else r*.4)*math.sin(math.pi*i/5+t)) for i in range(10)]
    M = dict(nose=[fl("side", R(40, -30, 80, 1), BOT), fl("bot", R(40, -30, 80, 30), BOT), fl("side", R(0, -30, 37, 30), DARK), fl("top", R(0, -30, 37, 30), DARK), fl("bot", R(0, -30, 37, 30), DARK), fl("side", R(37, -30, 41, 30), GOLD), fl("top", R(37, -30, 41, 30), GOLD), fl("bot", R(37, -30, 41, 30), GOLD), fl("top", [(41, -4), (73, -7), (73, 7), (41, 4)], DARK), ("side", ln((56, -30), (56, 30)))])
    F = [fl("side", R(0, -30, 150, 2), BOT), fl("bot", R(0, -30, 150, 30), BOT), ("side", ln((72, 2), (128, 2)))] + [("side", ln((x, -20), (x, 15))) for x in (84, 112)]
    F += [fl("side", [(75, 18.2), (104, 22), (138, 26), (147, 31.5), (147, 45), (75, 45)], GLASS), fl("top", R(75, -11, 147, 11), GLASS)]
    for x in (82, 102, 122): F += [fl("side", [(x, 15+(x-72)*.13), (x+2, 15+(x-72)*.13), (x+4, 45), (x+2, 45)], TOP), fl("top", R(x+2.6, -11, x+4.4, 11), TOP)]
    F += [("side", dict(pts=R(92, 6, 98, 10), fill=DARK, stroke=None)), fl("side", st(106, 9, 4.5), GOLD)]
    F += [("top", ln((x, -30), (x, 30))) for x in (185, 230, 285)] + [("side", ln((x, 15), (x, 40))) for x in (185, 230, 285)] + [("top", k_((x-4, 0), (x+4, 0), w=.4)) for x in (72, 104, 150)]
    M["fus"] = F; M["nose"] += [("top", k_((x-4, 0), (x+4, 0), w=.4) | dict(stroke="#FFFFFF" if x < 60 else "#000000")) for x in (25, 72)]
    P, Q, W, E, H = [], [], [], [], []; bw = lambda x: float(np.interp(x, [150, 335], [11.2, 6.4]))
    cross = lambda x, y, r=1.8: [k_((x-r, y), (x+r, y)), k_((x, y-r), (x, y+r))]
    deck = lambda s: [(x, s*y) for x, y in DECK]
    for s in (1, -1):
        y = lambda *q: [(a, s*b) for a, b in q]
        P += [("top", ln(*y((150, 17), (150, 43)))), ("top", ln(*y((178, 17), (178, 52)))), fl("top", y((126, 18), (146, 18), (146, 34), (126, 29)), PANEL), ("top", ln(*y((205, 16), (205, 61)))), ("top", ln(*y((284, 13), (284, 48)))), ("top", ln(*y((255, 14), (255, 54)))), ("top", ln(*y((356, 14), (356, 3))))]
        P += [("top", k_(*y((150, bw(150)), (335, bw(335))))), ("top", k_(*y((335, bw(335)), (335, 0)))), ("top", dict(pts=y((296, FY-6), (354, FY-6), (354, FY+6), (296, FY+6)), stroke="#000000", w=.12))]
        n = [(NAC[i][0], NAC[i][1]) for i in range(3)]; o = [(NAC[i][0], NAC[i][2]) for i in (2, 1, 0)]
        Q += [("bot", dict(pts=y(*n, *o), fill="#E3E7E9", stroke="#000000", w=.2)), ("bot", dict(pts=y((xb, 50), (xb+5, 46), (xb+5, 54)), fill="#FFE14D", stroke="#000000", w=.2))]
        for x, w in ((wing(Y0)[0], Y0), (277, Y0), (298, 41), (292.2, 2), (346, 2)): Q += [("bot", c) for c in cross(x, s*w)]
        for v in ("top", "bot"):
            d = [(x, w) for x, w in DECK if w > 0 or x == 372]; W.append((v, dict(pts=deck(s), fill="#ECECEC", stroke="#000000", w=.2)))
            lead = lambda q, d=0: wing(q)[0]+d
            W += [(v, ln(*y((lead(70, .74*wing(70)[1]), 70), (lead(188, .74*wing(188)[1]), 188)))), (v, dict(pts=y(*disc(248, 135, 8.5)), fill=NAVY, w=.2)), fl(v, y(*st(248, 135, 7.6, math.pi)), GOLD)] + [(v, ln(*y((lead(q, .74*wing(q)[1]), q), (lead(q, wing(q)[1]), q)))) for q in (90, 120, 160)]
            H += [(v, ln(*y((340, 48), (368, 96))))]
        W += [("bot", c) for x in (B0, B1) for w in (Y0+2, ARM) for c in cross(x, s*w)]
        W += [fl("top", y((lead(186), 186), (lead(195), 195), (282, 195), (lead(186, wing(186)[1]), 186)), NAVY), fl("top", y((lead(183), 183), (lead(186), 186), (lead(186, wing(186)[1]), 186), (lead(183, wing(183)[1]), 183)), GOLD)]
        H += [("top", dict(pts=y((FX0, FY-6), (FX1, FY-6), (FX1, FY+6), (FX0, FY+6)), closed=True, stroke="#000000", w=.2)), ("top", k_(*y((FX0, FY), (FX1, FY)))), ("top", dict(pts=deck(s), stroke="#000000", w=.2)), ("bot", dict(pts=deck(s), stroke="#000000", w=.2))]
    E = [fl("side", R(100, -30, 400, 3), BOT), fl("bot", R(100, -60, 400, 60), BOT), ("side", ln((118, 3), (352, 3)))] + [(v, ln((x, -60), (x, 60))) for v in ("side", "bot") for x in (150, 195, 265, 310)] + [fl(v, R(352, -60, 380, 60), NOZ) for v in ("side", "bot")] + [(v, dict(pts=[(x, -60), (x, 60)], closed=False, stroke=DARK, w=.4)) for v in ("side", "bot") for x in (358, 366)]
    E += [("side", dict(pts=R(272, 7, 290, 13), w=.15))]
    M.update(decktop=P, deckbot=Q, wing=W, hstab=H, nac=E)
    M["fin"] = [fl("side", [(280, 71), (400, 71), (400, 74.5), (280, 74.5)], GOLD), fl("side", st(341, 51, 10), GOLD), ("side", dict(pts=[(357, 26), (372, 68)], closed=False, stroke=GOLD, w=.3))]
    structure()
    for k in ("lowL", "lowR", "floor1", "floor-1"):
        for f in SHOW[k].faces: f.fill = "#ECECE8" if k[0] == "l" else "#DDE2E5"
    base = dict(nose=TOP, fus=TOP, decktop=TOP, deckbot=BOT, wing=TOP, hstab=TOP, nac=TOP, fin=NAVY)
    for pc in pieces.values():
        if pc.comp not in base: continue
        for f in pc.faces:
            f.art = []; f.fill = BOT if f.n[2] < -.6 and pc.comp != "nose" else base[pc.comp]
            for v, kw in M[pc.comp]: mark(f, v, **kw)

BODY = ["A3", "A4", "A5"]; NOSE = ["A1", "A2"]; WINGS = ["WL", "WR"]; DECKS = ["P1", "P2"]; TAILP = ["H1", "H2"]; FINS = ["FL", "FR"]; ENGS = ["E1L", "E2L", "E1R", "E2R"]
def items(new, old=(), move={}):
    t = math.radians(DIH)
    def it(k, o):
        d = V(*move.get(k, (0, 0, 0))); pc = pieces.get(k) or SHOW[k]; tilt = k[0] not in "AJ"
        def tf(p):
            if tilt: s = 1 if p[1] >= 0 else -1; y, z = abs(p[1]), p[2]-ZD; p = V(p[0], s*(y*math.cos(t)-z*math.sin(t)), ZD+y*math.sin(t)+z*math.cos(t))
            return p+d
        return pc, tf, o
    return [it(k, True) for k in old] + [it(k, False) for k in new]
def steps():
    b = BAL; fly = WINGS+DECKS+TAILP; core = ["coreL", "coreR"]; floor = ["floor1", "floor-1"]; ref = (YT-0)*math.sin(math.radians(DIH))
    return [
    ("Wings on the beam", ["K", "WL", "WR"], items(["beam"], ["lowL", "lowR"]), (35, 48),
     f"Fold strip K like an accordion into {LAYERS} layers and glue them together. Before the glue dries, bend it a little at the middle line: each end {ARM*math.sin(math.radians(DIH)):.0f} mm up. Prick a pin through the four crosses at the beam on each wing. Lay both wings with the inside up and glue the beam between the pin holes."),
    ("Close the wings", [], items(WINGS, ["beam"]), (35, 40),
     "Crease the front edge sharply and the second fold only gently. Put glue on the beam and on the back edge flap, fold the upper side over and press the back edge flat. Keep the wings free of twists: both back edges must lie flat on the table edge. The grey roots stay visible for now: they go inside the deck."),
    ("Tailplane and fin cores", ["H1", "H2", "C1", "C2", "C3", "C4", "C5"], items(core, ["H1", "H2"]), (140, 30),
     "Glue H2, C1 and H1 into a sandwich and bend it at the middle line like the beam. Glue the fin cores together: C2 to C3 and C4 to C5, but not their feet. Fold one foot to each side and glue the feet in the boxes on H1. The fins lean a little to the outside."),
    ("Lower deck", ["P2"], items(WINGS+["H1"]+core, floor), (140, 38),
     "Bend P1 and P2 a little at the middle line. Prick a pin through the crosses of P2. Lay P2 with the printed side down over two flat books, so that both sides rise. Glue the wings and the tailplane on it: the corners at the pin holes, the edge of P2 along the edge of the grey areas."),
    ("Upper deck and fins", ["P1", "FL", "FR"], items(["P1"]+FINS, WINGS+["H1", "P2"]), (140, 34),
     "Cut the two slots in P1. Test: lower P1 over the fin cores and press it down. Then put glue on all of P2, the wing roots and the tailplane, close the deck and press all the edges together. Fold each fin skin F around its core, glue it, and glue its flaps on the deck. Let it dry over the two books."),
    ("Engines", ENGS, items(ENGS, fly+FINS), (35, -28),
     "Fold the engines into open channels. Glue the front and back parts together, then glue the long flaps on the shaded areas under P2. The flaps can point outwards or inwards. The engines stay open at both ends, so that the air flows through. They also make the deck stiff."),
    ("Body tubes", BODY+["J2", "J3"], items(BODY+["J2", "J3"], move=dict(A3=(-40, 0, 0), J2=(-20, 0, 0), J3=(20, 0, 0), A5=(40, 0, 0))), (35, 24),
     "Do not fold the tubes: roll them round a thick pen and glue the long seams, flap inside. Press the bottom of A5 flat: it lies on the deck later. Glue the smooth half of joiner J2 into the back of A3 and J3 into the back of A4. When they are dry, put glue on the flaps that stick out and slide on the next tube. The black marks on top must meet."),
    ("Body on the deck", [], items(BODY, fly+FINS+ENGS), (35, 30),
     "Test it first: A4 fits in the notch at the front, and the flat bottom of A5 lies between the two long lines on P1. Glue A5 down from the front to the back, press it over the wing beam too, and glue the two flaps of P2 on the sides of A4. Look from the front and from above: the nose must point straight ahead."),
    ("Nose and balance", NOSE+["J1"], items(NOSE+["J1"], fly+FINS+ENGS+BODY, dict(A1=(-40, 0, 0), A2=(-28, 0, 0), J1=(-13, 0, 0))), (35, 22),
     f"Glue cone A1 on the flaps of A2 and the flaps of J1 into the back of A2. Press about {b['w']:.0f} g of clay into the tip. Slide the nose into A3 WITHOUT glue. Bend the back edge of both tailplanes up {LIFT:.0f} mm, at the line that runs along it. Rest the deck on two fingertips at the yellow triangles, {b['xcg']-118:.0f} mm behind the front of the engines. The plane must hang level or slightly nose down. Change the clay until it does."),
    ]

if __name__ == "__main__":
    m.INSPIRED = "Inspired by the Grumman F-14 Tomcat. Not made or approved by its maker."
    m.HERE, m.TITLE, m.FILE, m.SUB, m.TEAL = HERE, "Twin-Tail Glider", "twin-tail-glider", "1:50 paper jet that is built to glide, for adults", NAVY
    m.build, m.balance, m.paint, m.steps, m.items, m.ORDER = build, balance, paint, steps, items, "E2R K WR E1R C2 A5 P1 FR E2L H1 A2 WL A4 C5 J1 A1 J2 C3 H2 P2 J3 FL E1L C4 A3 C1".split()
    m.wing, m.WB = (lambda y: (118, 0)), 0
    m.SIZE = "38 cm long, 39 cm wingspan, 9 cm tall."; m.EVERY = NOSE+BODY+WINGS+DECKS+["H1", "H2"]+FINS+ENGS
    m.GLIDE = "Expected glide from shoulder height: very roughly 5 to 8 m."
    m.paper_note = lambda b: f"With 80 g paper it is softer and needs only about {b['w']*.8:.0f} g of clay: always trust the balance test."
    m.FIX = m.FIX[:-1] + [("The nose gets dented", "Take the nose out, press it round again from the inside and put it back. That is why it is not glued.")]
    m.NAMES = [("A1-A5", "body tubes"), ("J1-J3", "joiners inside the body"), ("P", "deck: top (P1) and bottom (P2)"), ("K", "wing beam"), ("W", "wings"), ("H", "tailplane skins"), ("F", "fins"), ("C", "cores for the tailplane (C1) and fins (C2-C5)"), ("E", "engines")]
    m.REF, m.AREA = "front of the engines", "Wing and deck area"
    m.main()
