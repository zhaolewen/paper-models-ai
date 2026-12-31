# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Sailplane with very long, narrow wings and a thin body, an original design of 120 g paper only. Run: uv run make_long_wing_glider.py
The front half of the wing is a closed, stiff box with a T-shaped spar; the back half is a single, light layer.
The straight middle wing slides through the body. Uses the tools and page layout of the Double-Deck Glider."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "double-deck-glider"), str(HERE.parent / "shared")]
import make_double_deck_glider as m
from make_double_deck_glider import *
HERE = Path(__file__).resolve().parent

WHITE, RED, ORANGE, YELL, GLASS, PALE = "#FBFBF9", "#D8432F", "#F08A3C", "#F7C548", "#27435A", "#ECECE8"
m.PAPER, m.GSM = 120, 120e-6; T_ = .16               # paper and its thickness
# ---- wing: a straight middle part and two outer parts that go up -------------------------------------
YC, U, CR, CT, DIH = 130, 273, 64, 36, 8.             # half middle part, length of the outer part, chords, upward angle
XS, ZW, INC, TINC = 172, -.4, 2.6, 1.1                 # spar line, height of the wing, angles of wing and tailplane (calculated)
TOPP, LOWP = [(0, 0), (.1, .052), (.28, .08), (1, 0)], [(0, 0), (.28, 0), (.55, .05)]
OUT = [(1, 0), (.28, .08), (.1, .052), (0, 0), (.28, 0), (.55, .05)]                         # from the back edge round the front edge
def cu(u): return CR+(CT-CR)*max(u, 0)/U
def ku(u): return 1-.65*max(u, 0)/U                    # the wing also gets thinner towards the tip
def wpt(y, f, h=0, dx=0, dz=0):
    """point of the wing; y is measured along the wing, h in parts of the chord, dx and dz in mm"""
    s = 1 if y >= 0 else -1; u = abs(y)-YC; c = cu(u); a, v = (f-.28)*c+dx, h*c*ku(u)+dz; i, d = math.radians(INC), math.radians(DIH)
    x, z = XS+a*math.cos(i)+v*math.sin(i), v*math.cos(i)-a*math.sin(i)
    if u <= 0: return np.array([x, y, ZW+z])
    t = min(1, u/20)                                  # both parts meet in the same outline at the joint
    return np.array([x, s*(YC+u*math.cos(d)-z*math.sin(d)*t), ZW+z*(1-t+t*math.cos(d))+u*math.sin(d)])
SEMI = wpt(YC+U, .28)[1]
# ---- body: x, half width, top, bottom, flat sides (1) or round (0) -------------------------------------
FUS = [(0, 0, -4, -4, 0), (20, 7, 4, -10, 0), (50, 9, 11.4, -11.4, 1), (242, 8.4, 10.2, -8.8, 1), (504, 4.6, 4.8, -4.6, 0)]
BOXY = [(1, .2), (1, .66), (.74, .93), (.26, 1)]
def fus(i):
    x, w, t, b, k = FUS[i]; c, h = (t+b)/2, (t-b)/2; R = []
    for j in range(4):
        a = math.radians(11.25+22.5*j); R.append((w*(math.cos(a)*(1-k)+BOXY[j][0]*k), h*(math.sin(a)*(1-k)+BOXY[j][1]*k)))
    H = [(y, -z) for y, z in R[::-1]]+R
    return [(x, y, c+z) for y, z in H]+[(x, -y, c+z) for y, z in H[::-1]]
def ring(x, gap=0.):
    i = min(max(k for k, f in enumerate(FUS) if f[0] <= x), len(FUS)-2); t = (x-FUS[i][0])/(FUS[i+1][0]-FUS[i][0])
    P = [np.array(a, float)*(1-t)+np.array(b, float)*t for a, b in zip(fus(i), fus(i+1))]; c = np.mean(P, axis=0); w, h = max(q[1] for q in P), max(q[2] for q in P)-c[2]
    return [(x, q[1]*(1-gap/w), c[2]+(q[2]-c[2])*(1-gap/h)) for q in P]
def topz(x): return max(q[2] for q in ring(x))
XF = 228                                              # the boom starts here, inside the main body, which ends at 242
# ---- tail ------------------------------------------------------------------------------------------------
TZ, S0, X1 = .2, 466, 504                             # height of the tailplane, front of the slots, end of the body
TAILX = [(S0+.5, 0), (474.5, 62), (479, 68), (498, 68), (501, 62), (503, 0)]
def tz(x, d=0): return TZ+d-(x-485)*math.tan(math.radians(TINC))
FIN = [(448, None), (479, 66), (502, 66), (503, None)]
def finpts(): return [(x, 0, topz(x) if z is None else z) for x, z in FIN]
L0, L1, FT = 471, 498, 3.4                             # the feet of the fin
side = lambda p, s: (p[0], s*p[1], p[2])

def seek(pc, P):
    P = np.array(P, float); return next(f.flat(P) for f in pc.faces if any(np.allclose(t, P, atol=1e-6) for t in f.p3))
def face_with(pc, *P): return next(f for f in pc.faces if all(any(np.allclose(t, np.array(p, float), atol=1e-6) for t in f.p3) for p in P))
def skin(key, name, ya, yb, ends):
    """one wing part: the outline from the back edge, over the top, round the front edge and back up to the inside of the top"""
    A, B = [wpt(ya, *p) for p in OUT], [wpt(yb, *p) for p in OUT]
    pc = strip(name, A, B, "wing", (wpt(ya, .28, .04)+wpt(yb, .28, .04))/2, closed=False)
    L = [(seek(pc, a), seek(pc, b)) for a, b in zip(A, B)]
    for f in pc.faces: f.soft += pc.folds+pc.valleys
    pc.folds, pc.valleys = L[1:5], []
    f = face_with(pc, A[5], B[5]); pc.edge_tab(f, A[5], B[5], h=7, text="glue on the BACK of this flap, inside the wing: dotted fold on the line of the + signs", slope=.8); pc.valleys.append(pc.folds.pop())
    for P, on, t in ((A, ends[0], ends[0]), (B, ends[1], ends[1])):
        if on:
            for p, q in zip(P, P[1:]): pc.edge_tab(face_with(pc, p, q), p, q, h=8, text=t if math.dist(p, q) > 11 else "", slope=.25)
    reg(key, pc); return pc
def inside(key, ya, yb):
    """the top layer alone, for the pictures of the open wing"""
    P = [(1, 0), (.28, .08), (.1, .052), (0, 0)]
    SHOW[key] = chain("top layer", "spar", [[wpt(ya, *a), wpt(yb, *a), wpt(yb, *b), wpt(ya, *b)] for a, b in zip(P, P[1:])], [(0, 0, 1)]*3).finish()
def slab(key, P, Q, t):
    """solid strip for the pictures: lower line P, upper line Q, thickness t along x"""
    pc = Piece("strip", "spar"); D = V(t/2, 0, 0); P, Q = [np.array(p) for p in P], [np.array(q) for q in Q]
    for a, b, c, d in zip(P, P[1:], Q[1:], Q):
        for q, h in (([a-D, b-D, c-D, d-D], (-1, 0, 0)), ([a+D, b+D, c+D, d+D], (1, 0, 0)), ([a-D, b-D, b+D, a+D], (0, 0, -1))): pc.add(q if np.dot(normal(q), V(*h)) > 0 else q[::-1], p=(500*len(pc.faces), 0))
    SHOW[key] = pc
GL, GA, GH, GE, US = 7, 40, 3.9, 3.3, 120             # joiner G: layers, length, height at the joint and at the end; length of the outer spars
def high(u): return .08*CR+(.08*CT*ku(U)-.08*CR)*max(u, 0)/U                                 # height of the wing at the spar
def spar(key, name, ys):
    """a strip with three folds: two feet under the top layer and a double middle that stands on the lower side, like a T"""
    f = 5; t = [wpt(y, .28, 0, 0, high(abs(y)-YC)-T_) for y in ys]; b = [wpt(y, .28, 0, 0, 2*T_) for y in ys]; g = [wpt(y, .28, 0, f, high(abs(y)-YC)-T_)-q for y, q in zip(ys, t)]
    Q = [[t[0]-g[0], t[1]-g[1], t[1], t[0]], [t[0], t[1], b[1], b[0]], [b[0], b[1], t[1], t[0]], [t[0], t[1], t[1]+g[1], t[0]+g[0]]]; H = [(0, 0, -1), (-1, 0, 0), (1, 0, 0), (0, 0, -1)]
    reg(key, chain(name, "spar", Q, H)); SHOW["b"+key] = chain(name, "spar", Q, H).finish()
def station(u):
    """outline of the closed outer wing, u mm from the joint, for the gauge"""
    c, h = cu(u), high(u)/.08; return [(x*c, z*h) for x, z in TOPP+LOWP[:0:-1]]
GAUGE = (60, 195)
EDGE, A3F = (2, 5, 10, 13), 6.2                       # corners of the flat sides; width of the glue flap of A3, which must end before the first fold
STEP = dict(WC=1, K=1, WL=3, WR=3, SL=3, SR=3, X=3, A3=4, A4=4, D=4, GL=6, GR=6, H1=8, H2=8, C1=8, C2=8, C3=8, F=8, A1=9, A2=9, J1=9)
def build():
    pieces.clear(); where.clear(); SHOW.clear()
    # ---- body: nose, main body and boom; the main body is closed round the end of the boom, so it always fits
    mid = lambda a, b: ((a[0][0]+b[0][0])/2, 0, np.mean([q[2] for q in a+b]))
    a, b = [(0, 0, -4)]*16, fus(1); reg("A1", rolled(strip("Nose tip", a, b, "fus", mid(a, b), side=FRONT, h=4), 5))
    a, b = fus(1), fus(2); reg("A2", rolled(strip("Nose", a, b, "fus", mid(a, b), front="A1", side=FRONT, h=4), 6))
    a, b = fus(2), fus(3); pc = rolled(strip("Main body", a, b, "fus", mid(a, b), side=FRONT), A3F)
    for i in EDGE: pc.folds.append((seek(pc, a[i]), seek(pc, b[i])))                         # four folds keep the sides flat
    room = min(sum(math.dist(q[i], q[i+1]) for i in (0, 1)) for q in (a, b)); assert A3F < room-1, ("flap of A3 reaches the fold", room)
    reg("A3", pc)
    a, b = ring(XF, T_+.05), fus(4); pc = rolled(strip("Tail boom", a, b, "fus", mid(a, b), side=FRONT), 14); reg("A4", pc)
    a, b = ring(50, T_), ring(66, T_); reg("J1", rolled(strip("Joiner: close it inside A3", a, b, "joint", mid(a, b), front="A2", side=FRONT, h=5), 13))
    # ---- middle wing, outer wings, spars and joiners
    skin("WC", "Middle wing", -YC, YC, ("in WL", "in WR")); inside("inC", -YC, YC)
    spar("K", "Middle spar: fold it into a T", (-YC+.5, YC-.5)); line = lambda ys, h, dx: [wpt(y, .28, 0, dx, h) for y in ys]
    for s, L, w in ((1, "R", "right"), (-1, "L", "left")):
        skin(f"W{L}", f"Outer wing, {w}", *((s*YC, s*(YC+U)) if s > 0 else (s*(YC+U), s*YC)), ("", "")); inside(f"in{L}", *((s*YC, s*(YC+U)) if s > 0 else (s*(YC+U), s*YC)))
        spar(f"S{L}", f"Outer spar, {w}: fold it into a T", (s*(YC+.5), s*(YC+US)) if s > 0 else (s*(YC+US), s*(YC+.5)))
        ys = (s*(YC-GA), s*YC, s*(YC+GA)); d = -T_-GL*T_/2-.1; slab(f"g{L}", line(ys, .4, d), [wpt(y, .28, 0, d, .4+(GE if abs(y) > YC+1 else GH)) for y in ys], GL*T_)
        r = GA*math.sin(math.radians(DIH)); e = GA*math.cos(math.radians(DIH)); H = r+GH+1.8; o = [(-GA, .9), (0, .9), (e, .9+r), (e-GE*math.sin(math.radians(DIH)), .9+r+GE), (-.2, .9+GH), (-GA, .9+GH)]
        o = [(s*x, z) for x, z in o]; X0, X2 = sorted((-s*(GA+1.5), s*(e+1.5)))
        pc, to = flat(f"G{L}", f"Wing joiner, {w}: fold, glue, then cut out", R(X0, 0, X2, H*GL), XS-2, [o], GL, [((X0, k*H), (X2, k*H)) for k in range(1, GL, 2)], [((X0, k*H), (X2, k*H)) for k in range(2, GL, 2)], Polygon(o).area)
        pc.lines = [to([(0, 0), (0, H)])]
        a = to([(-s*GA*.5, H*1.45), (s*e*.55, H*1.45)]); pc.marks += [(*a[0], "middle wing", 6, 0), (*a[1], "outer wing, goes up", 6, 0)]
    # ---- lining of the body round the wing openings, and the gauge for the outer wings
    O = [wpt(0, *p) for p in TOPP+LOWP[:0:-1]]; o = Polygon([(p[0], p[2]) for p in O]).buffer(.35, 2); BAL["slot"] = list(o.exterior.coords)[:-1]
    xa, za, xb, zb = o.bounds; C = ring((xa+xb)/2); z0, z1 = C[2][2], C[5][2]; assert za-z0 > 2 and z1-zb > 1.4 and xb+4 < XF, (o.bounds, z0, z1)
    # the lining is a copy of the flat main body: openings and folds lie exactly on those of A3
    A3 = pieces["A3"]; top = lambda x: (V(*ring(x)[7])+V(*ring(x)[8]))/2; onto = lambda P: min(A3.faces, key=lambda f: abs(np.dot(P-f.O, f.n))+50*Polygon(f.p2).distance(Point(f.flat(P)))).flat(P)
    x0, x1 = xa-13, xb+5; o0, o1 = (np.array(onto(top(x))) for x in (x0, x1)); e = (o1-o0)/np.linalg.norm(o1-o0); loc = lambda P: (float(np.dot(np.array(onto(V(*P)))-o0, e)), float(e[0]*(np.array(onto(V(*P)))-o0)[1]-e[1]*(np.array(onto(V(*P)))-o0)[0]))
    wall = lambda x, z, s: (x, s*ring(x)[3][1], z); hs = [[loc(wall(x, z, s)) for x, z in BAL["slot"]] for s in (1, -1)]; ed = {i: [loc(ring(x)[i]) for x in (x0, x1)] for i in EDGE}
    lo, hi = sorted((ed[2], ed[13]), key=lambda q: q[0][1]); pts = [(lo[0][0], lo[0][1]+.8), (lo[1][0], lo[1][1]+.8), (hi[1][0], hi[1][1]-.8), (hi[0][0], hi[0][1]-.8)]
    pc, to = flat("D", "Lining: glue it behind A3", pts, (x0+x1)/2, hs, valleys=[tuple(ed[5]), tuple(ed[10])]); assert all(Polygon(pts).buffer(-2).contains(Polygon(h)) for h in hs)
    BAL["slot"] = list(BAL["slot"]); a = to([((x1-x0)/2, -.8), (5.5, -.8)]); pc.marks += [(*a[0], "top of the body", 6, 0), (*a[1], "< nose", 6, 0)]
    hs = []
    for k, u in enumerate(GAUGE): q = Polygon(station(u)).buffer(.35, 2); hs.append([(x+(4 if k == 0 else 7), z+(13 if k == 0 else 3)) for x, z in list(q.exterior.coords)[:-1]])
    pc, to = flat("X", "Gauge for the outer wings", R(0, 0, 66, 21), 0, hs, area=.01); at_ = to([(52, 15), (52, 5)])
    for q, t in zip(at_, "12"): pc.marks.append((*q, t, 9, 0))
    # ---- tail
    T = TAILX+[(x, -y) for x, y in TAILX[-2:0:-1]]
    for key, n, up, d in (("H1", "Tailplane, top", 1, .2), ("H2", "Tailplane, bottom", -1, -.2)):
        h = Piece(n, "hstab"); q = [(x, y, tz(x, d)) for x, y in T]; h.add(q if normal([np.array(t) for t in q])[2]*up > 0 else q[::-1]); reg(key, h)
    core = Polygon(T).buffer(-2, join_style=2); flat("C1", "Tailplane core", list(core.exterior.coords)[:-1], core.centroid.x)
    F = finpts(); v = Piece("Fin", "fin"); f = v.add(F if normal([V(*t) for t in F])[1] > 0 else F[::-1]); g = v.hinge(f, F, (0, -1, 0), F[1], F[2])
    for t in (f, g): v.edge_tab(t, F[3], F[0], h=3.6, text="body")
    reg("F", v)
    q = Polygon([(p[0], p[2]) for p in F]).buffer(-2.2, join_style=2); zf = lambda x: tz(x, .35)
    leg = Polygon([(L0, zf(L0)), (L0, topz(L0)+4), (L1, topz(L1)+4), (L1, zf(L1)), (L1-1.5, zf(L1)-FT), (L0+1.5, zf(L0)-FT)]); q = unary_union([q, leg]).simplify(.02); assert q.geom_type == "Polygon"
    for k in (0, 1):
        pc, to = flat(f"C{k+2}", f"Fin core, layer {k+1}", list(q.exterior.coords)[:-1], q.centroid.x, **{"folds" if k == 0 else "valleys": [((L0, zf(L0)), (L1, zf(L1)))]})
        m.foot(pc, to, (L0+L1)/2, tz(484)-2.1, 4.5)
    cp = SHOW["core"] = Piece("core", "spar"); G = [(x, 0, z) for x, z in list(q.exterior.coords)[:-1] if z > zf(x)-.5]; cp.add(G); cp.add(G[::-1], p=(500, 0))
    for s, L in ((1, "R"), (-1, "L")):
        for t, u in zip("12", GAUGE): label(pieces[f"W{L}"], wpt(s*(YC+u-3.5), .72, .031), (0, 1, 0), t, 8)
    for k, pc in pieces.items(): pc.name += f" (step {STEP[k]})"
    for s in (1, -1): SHOW[f"leg{s}"] = chain("foot", "spar", [[(L0, 0, zf(L0)), (L1, 0, zf(L1)), (L1-1.5, s*FT, zf(L1)+.1), (L0+1.5, s*FT, zf(L0)+.1)]], [(0, 0, 1)]).finish()

def balance():
    cam = lambda t: float(np.interp(t, [0, .1, .28, .55, 1], [0, .026, .04, .05, 0])); no = lambda t: 0.
    le = lambda y: wpt(y, 0); W = [(le(y)[1] if y else 0, le(y)[0], cu(y-YC), le(y)[2], INC, cam) for y in (0, YC, YC+U/2, YC+U)]
    T = [(y, np.interp(y, [0, 62, 68], [466.5, 474.5, 479]), np.interp(y, [0, 62, 68], [36.5, 26.5, 19]), tz(480), TINC, no) for y in (0, 40, 62, 68)]
    S = 2*(YC*CR+U*(CR+CT)/2); mac = 2*(YC*CR**2+U*(CR**2+CR*CT+CT**2)/3)/S
    vol = sum((b[0]-a[0])*(a[1]*(a[2]-a[3])+b[1]*(b[2]-b[3]))/2*math.pi/2 for a, b in zip(FUS, FUS[1:]))
    M, xm = m.mass(); BAL.update(flight.glider([W], [T], S, mac, M, xm, 20, 2*.87*vol/S, .15, .65))
    BAL["ar"] = (2*SEMI)**2/S; return BAL

def paint():
    xb = BAL["xcg"]; k_ = lambda *p, w=.2: dict(pts=list(p), closed=False, w=w, stroke="#000000"); ln = lambda *p, w=.12: dict(pts=list(p), closed=False, w=w); fl = lambda v, p, c: (v, dict(pts=p, fill=c, stroke=None))
    # body: canopy, one long line that gets thinner, openings and marks
    F = [fl("side", [(34, 3.6), (44, 2.6), (84, 3.6), (100, 7.5), (104, 30), (34, 30)], GLASS), fl("top", [(33, -3), (37, -20), (98, -20), (104, -3), (104, 3), (98, 20), (37, 20), (33, 3)], GLASS)]
    F += [fl("side", [(63, -30), (65.5, -30), (65.5, 30), (63, 30)], WHITE), fl("top", R(63, -20, 65.5, 20), WHITE)]
    F += [fl("side", [(0, -30), (504, -30), (504, -2.4), (228, -5.4), (104, -6.6), (50, -6.6), (0, -5)], RED), fl("bot", R(0, -20, 504, 20), RED), fl("side", [(0, -5), (50, -6.6), (104, -6.6), (228, -5.4), (504, -2.4), (504, -1.6), (228, -4), (104, -5), (50, -5), (0, -3.6)], YELL)]
    F += [("side", dict(pts=BAL["slot"], fill="#FFFFFF", stroke="#000000", w=.28))]
    F += [("side", k_((S0, tz(S0)), (X1, tz(X1)), w=.45)), ("top", k_((S0, 0), (X1, 0), w=.45))] + [("top", k_((448, y), (503, y), w=.15)) for y in (-3.4, 3.4)] + [("top", k_((x-4, 0), (x+4, 0), w=.4)) for x in (20, 242)] + [(v, k_((242, -40), (242, 40), w=.3)) for v in ("side", "top", "bot")] + [("top", k_((46, 0), (54, 0), w=.4) | dict(stroke="#FFFFFF"))]
    # wing: rudder lines, sunrise tips, a row of birds, places of the balance test
    W = []
    for s in (1, -1):
        p = lambda y, f, d=0: tuple(wpt(s*y, f, 0, d)[:2]); q = lambda a, b, f0=-.02, f1=1.02: [p(a, f0), p(b, f0), p(b, f1), p(a, f1)]
        for v in ("top", "bot"):
            W += [fl(v, q(372, 404), RED), fl(v, q(360, 372), ORANGE), fl(v, q(352, 360), YELL), (v, ln(p(200, .78), p(340, .78))), (v, ln(p(200, .78), p(200, 1))), (v, ln(p(340, .78), p(340, 1))), (v, ln(p(26, .78), p(118, .78))), (v, ln(p(26, .78), p(26, 1))), (v, ln(p(118, .78), p(118, 1)))]
        for y, r in ((222, 11), (246, 8.5), (266, 6.5)):
            c = p(y, .52); W.append(fl("top", [(c[0]+a*r, c[1]+s*b*r) for a, b in [(-.25, 1), (-.42, .55), (-.12, .1), (-.3, 0), (-.12, -.1), (-.42, -.55), (-.25, -1), (-.12, -.5), (.32, -.08), (.45, 0), (.32, .08), (-.12, .5)]], RED))
        W += [("bot", dict(pts=[(xb, s*30), (xb+5, s*26), (xb+5, s*34)], fill=YELL, stroke="#000000", w=.2)), ("top", k_((XS-16, s*8.9), (XS+44, s*8.9), w=.15)), ("bot", k_((XS-16, s*8.9), (XS+44, s*8.9), w=.15))]
        g = lambda y, f, h: tuple(wpt(s*y, f, h)[:2])
        for y in (24, 70, 122, 138, 204, 284, 340, 396): a = g(y, .55, .05); W += [("top", k_((a[0]-1.8, a[1]), (a[0]+1.8, a[1]))), ("top", k_((a[0], a[1]-1.8), (a[0], a[1]+1.8)))]
        W += [(v, k_(p(YC+u, -.02), p(YC+u, 1.02), w=.15)) for u in GAUGE for v in ("top", "bot")]
    H = []
    for s in (1, -1):
        for v in ("top", "bot"): H += [(v, ln((493, s*5), (493, s*64))), fl(v, [(400, s*60), (520, s*60), (520, s*70), (400, s*70)], RED), fl(v, [(400, s*57), (520, s*57), (520, s*60), (400, s*60)], YELL)]
    H += [("top", dict(pts=R(L0+1, -FT, L1-1, FT), stroke="#000000", w=.2)), ("top", k_((L0, 0), (L1, 0)))]
    N = [fl("side", R(400, 52, 520, 80), YELL), fl("side", R(400, 44, 520, 48), ORANGE), ("side", ln((491, 9), (491, 64)))]
    structure()
    for k in ("inC", "inL", "inR"):
        for f in SHOW[k].faces: f.fill = WHITE
    M, base = dict(fus=F, wing=W, hstab=H, fin=N), dict(fus=WHITE, wing=WHITE, hstab=WHITE, fin=RED)
    for pc in pieces.values():
        if pc.comp not in base: continue
        for f in pc.faces:
            f.art = []; f.fill = base[pc.comp]
            for v, kw in M[pc.comp]: mark(f, v, **kw)

BODY, NOSE, TAIL = ["A3", "A4"], ["A1", "A2"], ["H1", "H2", "F"]
def steps():
    b = BAL; up = wpt(YC+U, .28)[2]-wpt(YC, .28)[2]; ball = (b['w']/1.6*6/math.pi)**(1/3)*10; foot_ = ["leg1", "leg-1"]; out = lambda *k: dict((q, (-40, 130, -18) if q[-1] == "L" else (40, -130, 18)) for q in k)
    return [
    ("Middle wing: glue line and spar", ["WC", "K"], items(["inC", "bK"]), (35, -40),
     "The + signs show where the lower side meets the top. Prick a pin through each +, turn WC over and join the holes with a pencil line: the GLUE LINE. No glue on the + signs themselves. Crease the front edge sharply and the other folds gently. Fold K into a T and glue its double middle. Glue its two feet inside WC, one on each side of the second fold behind the front edge."),
    ("Middle wing: close it", [], items(["WC"]), (35, -32),
     "Put glue on the edge of the spar and on the BACK of the long grey flap, the side without print. Fold the lower side round the front edge and over the spar. The dotted fold must lie exactly ON the pencil line, and the flap behind it. Press it on a flat table, without twisting the wing. The back stays a single layer. The wing now has the shape of the opening in A3."),
    ("Outer wings", ["WL", "WR", "SL", "SR", "X"], items(["inL", "bSL", "WR"], move=out("inL", "bSL", "WR")), (35, -40),
     "Do the same: glue line, T-spar at the wide end, then close the wing with the dotted fold on the pencil line. Leave the 5 cm next to the wide end open for now. Beyond the spar the wing gets thin: that is right. Cut out gauge X and slide it over the tip: opening 2 must fit at line 2 and opening 1 at line 1. Correct the shape before the glue is dry."),
    ("Body", ["A3", "A4", "D"], items(BODY, move=dict(A4=(45, 0, 0))), (35, 20),
     "Cut the openings in A3 and D. Glue D flat on the back of A3, print up, with the openings exactly on each other. When dry, make the four folds: they keep the sides flat. Only A3 has folds: A2 and A4 are rolled and go from square to round by themselves. Roll A4 and glue its seam, flap inside. Lay A3 round the front end of A4, up to the line, and close it there with glue between them. Close the seam to the front. The marks on top must meet."),
    ("Wing through the body", [], items(["WC"], BODY), (35, 26),
     "Slide the middle wing through both openings, with the folded front edge towards the nose. If it is tight, make the opening a little bigger, never the wing smaller. The thin lines on the wing must be level with both sides of the body. Look from the front and from above: the wing must be square to the body. Then run glue along the whole cut edge on both sides: this makes the body firm again."),
    ("Joiners", ["GL", "GR"], items(["bK", "gL", "gR", "inC"], ["A3", "A4"]), (35, -34),
     f"Fold G like an accordion into {GL} layers, glue them, let them dry under books and cut out the shape once, through all the layers. Test it: it slides into the end of the middle wing, against the front of the spar, up to the short line. The free end points up. Then glue it in. Do the other side in the same way."),
    ("Outer wings on", [], items(["WL", "WR"], ["WC"]+BODY), (35, 26),
     f"Put glue on G and on the flaps of the middle wing. Push them into the open end of the outer wing: the edges meet and G touches the front of the spar. Close the last 5 cm on the pencil line. Support the tip {up:.0f} mm higher than the joint, with books, until it is dry. Press the thin tips flat. Both tips must be equally high."),
    ("Tail", ["H1", "H2", "C1", "C2", "C3", "F"], items(TAIL+foot_, BODY, dict((k, (62, 0, 0)) for k in TAIL+foot_)), (140, 28),
     "Glue H2, C1 and H1 into a flat sandwich. Glue C2 and C3 together, but not their feet. Glue the fin F round them, flaps free. Fold one foot to each side and glue both in the box on H1, with the fin upright. Cut the three thick lines at the end of A4. Slide the tail in from the back until it stops, glue it, and glue the flaps of the fin on top of the body."),
    ("Nose and balance", NOSE+["J1"], items(NOSE+["J1"], BODY+["WC", "WL", "WR"]+TAIL, dict(A1=(-38, 0, 0), A2=(-28, 0, 0), J1=(-14, 0, 0))), (35, 20),
     f"Roll J1, put it into the front of A3 and let it spring open until it touches the inside. Glue only its seam, and take it out: now it fits. Glue its flaps into the back of A2, and cone A1 on the small front flaps of A2. Press about {b['w']:.0f} g of clay into the tip, a ball about {ball:.0f} mm wide. Slide the nose into A3 WITHOUT glue. Rest the wing on two fingertips at the yellow triangles, {b['xcg']-wpt(0, 0)[0]:.0f} mm behind the front edge. It must hang level or slightly nose down. Change the clay until it does. Glue the nose after good flights."),
    ]

if __name__ == "__main__":
    m.HERE, m.TITLE, m.FILE, m.SUB, m.TEAL = HERE, "Long-Wing Glider", "long-wing-glider", "Paper sailplane with very long wings and a thin body, for adults", RED
    m.INSPIRED = "An original design, shaped like a sailplane."
    m.build, m.balance, m.paint, m.steps, m.ORDER = build, balance, paint, steps, "WL F SR WR C2 A3 A1 D WC GL K A2 A4 X C3 GR SL H2 J1 C1 H1".split()
    m.wing, m.WB = (lambda y: (wpt(0, 0)[0], CR)), 0
    m.SIZE = f"{2*SEMI/10:.0f} cm wingspan, 50 cm long, 7 cm tall."
    m.EVERY = NOSE+BODY+["WC", "WL", "WR"]+TAIL
    m.paper_note = lambda b: f"With 100 g paper it flies slower, but it is softer. It then needs only about {b['w']*100/120:.0f} g of clay. Heavier paper makes it fall faster."
    m.NAMES = [("A1 A2", "nose"), ("A3", "main body"), ("A4", "tail boom"), ("J1", "joiner inside the nose"), ("D", "lining of A3, round the wing openings"), ("WC", "middle wing"), ("WL WR", "outer wings"), ("K", "spar of the middle wing"), ("S", "spars of the outer wings"), ("G", "joiners between the wings"), ("X", "gauge, a tool: not part of the glider"), ("H", "tailplane, top and bottom"), ("F", "fin"), ("C", "cores for the tailplane (C1) and fin (C2, C3)")]
    m.CALC = "Calculated (version 1 flew well, this version has not flown yet)"
    m.REF, m.AREA = "front edge of the wing", "Wing area"
    m.PUSH, m.TOOLS = "so a gentle push is enough", "scissors, craft knife, steel ruler, a pin, a pencil, and white glue in thin layers"
    m.GLIDE = "Expected from shoulder height: very roughly 3 to 5 seconds and 10 to 15 m."
    m.FLY = ["Version 1 flew well even in an apartment. For longer flights, go to a sports hall, or outside when there is no wind at all, over long soft grass. Long wings feel every breath of wind.",
        "Hold the body just behind the wing. Push it forwards gently, level or slightly down, at jogging speed. Never throw it hard or upwards: the long wings can bend.",
        "Change only one thing at a time and make very small bends.", "When it glides straight, let it go from a higher place, such as a gentle hill or a balcony in a hall. Twice as high means twice as long in the air."]
    m.FIX = [("Nose rises, stops, then drops", "Add a little clay to the nose, or bend the back edge of the tailplane down 1 mm."), ("Dives", "Bend the back edge of the tailplane up 1 mm. If that is not enough, remove a little clay."),
        ("Turns to one side", "Look from behind for a twisted wing and straighten it between your fingers. Then bend the back edge of the fin 1 mm away from the turn."), ("The wings flap or swing", "You threw it too fast. Push it more gently.")]
    m.main()
