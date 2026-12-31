# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Double-deck airliner, inspired by the Airbus A380, 1:120, light enough to glide, made of one kind of paper. Run: uv run make_double_deck_glider.py"""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from papercraft import *
from papercraft import _parts
from shapely.geometry import Point
import flight
from reportlab.pdfgen import canvas

INSPIRED = "Inspired by the Airbus A380. Not made or approved by Airbus."
TITLE, FILE, SUB = "Double-Deck Glider", "double-deck-glider", "1:120 paper airliner that is built to glide, for adults"
WHITE, TEAL, SUN, CORAL, WINGC, GLASS, GREY = "#FAFBFB", "#12666F", "#F3B33E", "#E4694B", "#D3DADD", "#22323B", "#B4BDC2"
PAPER = 120                                       # one paper for every part, g per m2
GSM, GLUE, LAYERS = PAPER*1e-6, 1.08, 10          # g per mm2; 8 % extra for glue; layers in the wing beam
pieces, where = {}, {}
def reg(key, pc): pieces[key] = pc.finish(); return pc

# ---- fuselage: six rolled tubes without folds; flat vertical sides where the wing is glued on ------
WB = 29.75
FUS = [(0, 0, -13, -13, 0), (18, 18, 9, -29, 0), (60, 27.5, 31, -34.5, 0), (170, WB, 35, -35, 1), (350, WB, 35, -35, 1), (492, 24.3, 32, -20, 0), (602, 2.5, 18.5, 12, 0)]
BOXY = [(1, -1), (1, -23), (.8, -32), (.3, -35)]
def fus(i):
    x, w, t, b, k = FUS[i]; m, h = (t+b)/2, (t-b)/2; R = []
    for j in range(4):
        a = math.radians(-11.25 - 22.5*j); e = (w*math.cos(a), m + h*math.sin(a))
        R.append((e[0]*(1-k) + BOXY[j][0]*w*k, e[1]*(1-k) + BOXY[j][1]*k))
    R = R[::-1] + [(w*math.cos(math.radians(11.25+22.5*j)), m + h*math.sin(math.radians(11.25+22.5*j))) for j in range(4)]
    return [(x, y, z) for y, z in R] + [(x, -y, z) for y, z in R[::-1]]
def ring(x, gap=0.):
    """outline of the body at x; gap > 0 makes it smaller, for the joiners inside"""
    i = min(max(k for k, f in enumerate(FUS) if f[0] <= x), len(FUS)-2); t = (x-FUS[i][0])/(FUS[i+1][0]-FUS[i][0])
    P = [np.array(a, float)*(1-t) + np.array(b, float)*t for a, b in zip(fus(i), fus(i+1))]; m = np.mean(P, axis=0)
    w, h = max(q[1] for q in P), max(q[2] for q in P)-m[2]
    return [(x, q[1]*(1-gap/w), m[2]+(q[2]-m[2])*(1-gap/h)) for q in P]
def topz(x): return np.interp(x, [f[0] for f in FUS], [(f[2]+f[3])/2 + (f[2]-f[3])/2*math.sin(math.radians(78.75)) for f in FUS])

# ---- wing ----------------------------------------------------------------------
YK, YT = 200, 332
def wing(y):
    """leading edge x, chord, height of the bottom at 28 % chord, incidence"""
    d = max(y, WB) - WB; c = np.interp(y, [WB, YK, YT], [153, 63, 35])
    return 179 + .744*d, c, -14 + d*math.tan(math.radians(5)), np.interp(y, [WB, YT], INC)
INC = (3.5, 1.0)                                  # 2.5 degrees of twist keeps the tips flying
PROF = [(0, 0), (.1, .052), (.28, .08), (1, 0)]
def wpt(y, f, h=0):
    x, c, z, i = wing(y); i = math.radians(i); u, v = (f-.28)*c, h*c
    return np.array([x + .28*c + u*math.cos(i) + v*math.sin(i), y, z - u*math.sin(i) + v*math.cos(i)])
def thick(f): return float(np.interp(f, [p[0] for p in PROF], [p[1] for p in PROF]))
XJ = 262                                          # straight wing beam through the fuselage
BH, PKT = 6.4, 7.0                                # height of the beam and of the pocket it slides into
def frac(y): x, c, *_ = wing(y); return (XJ - x)/c
YE = next(y for y in np.arange(WB, 200, .1) if XJ - wing(y)[0] - .28*wing(y)[1] < 11.5)    # pocket ends just behind the spar
Z0, Z1 = wpt(WB, frac(WB))[2], wpt(YE, frac(YE))[2]
def beamz(y): return Z0 + .25 + (Z1-Z0)*max(0, abs(y)-WB)/(YE-WB)                          # lower edge of the beam
side = lambda p, s: (p[0], s*p[1], p[2])
# ---- tail and engines -------------------------------------------------------------
TAILX = [(504, 0), (504+.79*22, 22), (584, 122), (604, 126), (550, 14), (550, 0)]
TZ, TDIH, TINC = 7.5, 6, 0.0
def tailpt(x, y): return (x, y, TZ + abs(y)*math.tan(math.radians(TDIH)) - (x-527)*math.tan(math.radians(TINC)))
ENG = [(207, 126, -26), (270, 215, -17.5)]
def nac(i, c):
    x, r = [(0, 14), (30, 14.6), (48, 10)][i]
    return [(c[0]+x, c[1]+r*math.cos(math.radians(18+36*k)), c[2]+r*math.sin(math.radians(18+36*k))) for k in range(10)]

BAL, SHOW = {}, {}
FRONT = "<  nose side        glue"
def rolled(pc, seam=8):
    """no fold lines round a tube: it is rolled, not folded; wide seam flap"""
    own = [(t["p"], t["q"]) for t in pc.tabs if t["text"] != FRONT]; loose = [f for f in pc.folds + pc.valleys if f not in own]
    for f in pc.faces: f.soft += loose
    pc.folds, pc.valleys = own, []
    for t in pc.tabs:
        if t["text"] == FRONT: t["h"] = seam; t["slope"] = .3; t["text"] = FRONT if math.dist(t["p"], t["q"]) > 26 else "< nose"
    return pc
def chain(name, comp, quads, hints):
    """long strip of faces, each hinged on the last one: quads are (a0, a1, b1, b0), next one starts at b0-b1"""
    pc = Piece(name, comp); q = quads[0]; f = pc.add(q if np.dot(normal([np.array(t, float) for t in q]), V(*hints[0])) > 0 else q[::-1])
    for q, h in zip(quads[1:], hints[1:]): f = pc.hinge(f, q, h, q[0], q[1])
    return pc
def label(pc, P, d, s, size=7):
    """text on the flat part at 3D point P, reading along the 3D direction d"""
    P, d = V(*P), V(*d); f = min(pc.faces, key=lambda f: abs(np.dot(P-f.O, f.n)) + 50*Polygon(f.p2).distance(Point(f.flat(P))))
    x, y = f.flat(P); pc.marks.append((x, y, s, size, math.degrees(math.atan2(np.dot(d, f.V), np.dot(d, f.U)))))
def flat(key, name, pts, at, hole=(), layers=1, folds=(), valleys=(), area=None, comp="core"):
    """flat inside part; weight counted at position x = at"""
    pc = Piece(name, comp); o = Polygon(pts); q = list(o.exterior.coords)[:-1]; q = q if o.exterior.is_ccw else q[::-1]
    f = pc.add([(x, y, 0) for x, y in q]); to = lambda P: [f.flat(V(x, y, 0)) for x, y in P]
    for h in hole: pc.cuts.append(to(h))
    pc.folds += [tuple(to(g)) for g in folds]; pc.valleys += [tuple(to(g)) for g in valleys]
    where[key] = ((area or o.area)*GSM*GLUE*layers, at); reg(key, pc); return pc, to

def foot(pc, to, x, z, size):
    """text on a glue foot, along its fold line"""
    a, b = to([(x-5, z), (x+5, z)]); pc.marks.append(((a[0]+b[0])/2, (a[1]+b[1])/2, "glue on H1", size, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))))

def build():
    pieces.clear(); where.clear(); SHOW.clear()
    # ---- body tubes A and joiners J
    for i in range(len(FUS)-1):
        c = ((FUS[i][0]+FUS[i+1][0])/2, 0, (FUS[i][2]+FUS[i][3]+FUS[i+1][2]+FUS[i+1][3])/4)
        a = [(0, 0, -13)]*16 if i == 0 else fus(i)
        pc = strip(["Nose tip", "Nose", "Front body", "Middle body", "Rear body", "Tail end"][i], a, fus(i+1), "tailend" if i >= 4 else "fus", c, front="A1" if i == 1 else "", side=FRONT, h=7)
        reg(f"A{i+1}", rolled(pc, 6 if i == 0 else 8))
    for k, (a, b, fr, re, nm) in enumerate(((60, 73, "A2", "", "nose to A3"), (158, 182, "", "", "A3 to A4"), (337, 350, "", "A5", "A4 to A5"), (479, 492, "", "A6", "A5 to A6")), 1):
        pc = strip(f"Joiner, {nm}", ring(a, .45), ring(b, .45), "joint", ((a+b)/2, 0, 0), front=fr, rear=re, side=FRONT, h=9); rolled(pc, 7)
        if k == 2:                                    # line round the middle: half goes into each tube
            M = ring(170, .45)
            for u, v in zip(M, M[1:]+M[:1]):
                f = min(pc.faces, key=lambda f: np.linalg.norm(np.mean(f.p3, axis=0)-(V(*u)+V(*v))/2)); f.art.append(([f.flat(V(*u)), f.flat(V(*v))], None, "#000000", .2, False))
        reg(f"J{k}", pc)
    # ---- wing skins, spars S, beam pockets P, root ribs R, side plates D
    for s, L in ((1, "R"), (-1, "L")):
        word = "right" if s > 0 else "left"
        for a, b, k, nm in ((WB, YK, 1, "inner"), (YK, YT, 2, "outer")):
            A = [side(wpt(a, *p), s) for p in PROF]; B = [side(wpt(b, *p), s) for p in PROF]; mid = wpt((a+b)/2, .4, .02)
            for key, nn, AA, BB, m, bot in ((f"U{k}{L}", "top", A, B, mid, ""), (f"W{k}{L}", "bottom", [A[-1], A[0]], [B[-1], B[0]], mid+[0, 0, 5], f"U{k}{L}")):
                pc = strip(f"Wing {nm} {nn}, {word}", AA, BB, "wing", side(m, s), closed=False, front=f"R{L}" if k == 1 else "", rear=f"{key[0]}2{L}" if k == 1 else "", bottom=bot, h=7 if k == 1 else 6, hf=5)
                if k == 1:                            # leave a gap in the root flaps for the wing beam
                    P = V(*side(wpt(WB, frac(WB), thick(frac(WB)) if nn == "top" else 0), s)); f = min(pc.faces, key=lambda f: abs(np.dot(P-f.O, f.n)) + 50*Polygon(f.p2).distance(Point(f.flat(P))))
                    t = min((t for t in pc.tabs if t["text"] == f"R{L}"), key=lambda t: LineString([t["p"], t["q"]]).distance(Point(f.flat(P))))
                    p, q = np.array(t["p"]), np.array(t["q"]); n = np.linalg.norm(q-p); d = np.dot(np.array(f.flat(P))-p, q-p)/n
                    pc.tabs.remove(t); pc.folds.remove((t["p"], t["q"]))
                    for e0, e1 in ((0, d-3), (d+3, n)): pc.tab(tuple(p+(q-p)*e0/n), tuple(p+(q-p)*e1/n), h=5, text=f"R{L}")
                reg(key, pc)
        # spar: a strip folded into an upside-down T, glued on the lower skin by its feet
        for k, (y0, y1, up) in enumerate(((WB+7, YK, 0), (YK-12, 306, .3)), 1):
            b0, b1 = [wpt(y, .28)+[0, 0, .15] for y in (y0, y1)]; t0, t1 = [b+[0, 0, .08*wing(y)[1]-.7+up] for b, y in ((b0, y0), (b1, y1))]; g = unit(np.cross(b1-b0, V(0, 0, 1)))*5; g = g if g[0] > 0 else -g
            Q = [[b0-g, b1-g, b1, b0], [b0, b1, t1, t0], [t0, t1, b1, b0], [b0, b1, b1+g, b0+g]]
            Q = [[tuple(side(p, s)) for p in q] for q in Q]; pc = chain(f"Spar {'inner' if k == 1 else 'outer'}, {word}", "spar", Q, [(0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, 0, 1)])
            m = np.mean([Q[0][0], Q[0][1]], axis=0); d = (V(*Q[0][1])-V(*Q[0][0]))*s; label(pc, np.mean(Q[0], axis=0)*.8+np.mean(Q[0][2:], axis=0)*.2, unit(d), "foot: glue on W", 5.5); reg(f"S{k}{L}", pc)
        # pocket for the beam
        z = lambda y: Z0 + .15 + (Z1-Z0)*(y-WB)/(YE-WB); y0, y1 = WB+1, YE; e = 1.2
        c = lambda x, h: [(XJ+x, y0, z(y0)+h), (XJ+x, y1, z(y1)+h)]
        L6 = [c(-e-5, 0), c(-e, 0), c(-e, PKT), c(e, PKT), c(e, 0), c(e+5, 0)]; Q = [[side(p, s) for p in (a[0], a[1], b[1], b[0])] for a, b in zip(L6, L6[1:])]
        reg(f"P{L}", chain(f"Beam pocket, {word}", "spar", Q, [(0, 0, 1), (-1, 0, 0), (0, 0, 1), (1, 0, 0), (0, 0, 1)]))
        rib = [wpt(WB, *p) for p in PROF]; o = Polygon([(-s*p[0], p[2]) for p in rib]).buffer(-.25, join_style=2)
        lo, hi = beamz(0)-.3, beamz(0)+BH+.3; BAL["slot"] = (lo, hi); hole = [R(-s*XJ-1.1, lo, -s*XJ+1.1, hi)]
        pc, _ = flat(f"R{L}", f"Wing root rib, {word}", list(o.exterior.coords)[:-1], 250, hole)
        x0, y0, x1, y1 = -50, -22.5, 50, -1.5        # two layers, folded along the lower edge
        pc, to = flat(f"D{L}", f"Side plate, {word} (inside A4)", R(x0, 2*y0-y1, x1, y1), XJ, [R(-1.1, lo, 1.1, hi), R(-1.1, 2*y0-hi, 1.1, 2*y0-lo)], folds=[((x0, y0), (x1, y0))])
        a = to([(30, -6)])[0]; pc.marks.append((*a, "UP", 7, 0))
        for e, c in enumerate(ENG):
            c = (c[0], s*c[1], c[2]); m = e*2 + (1 if s < 0 else 2)
            reg(f"M{m}", rolled(strip(f"Engine {m} cowl", nac(0, c), nac(1, c), "eng", (c[0]+15, c[1], c[2]), rear=f"N{m}", side=FRONT, h=4), 6))
            reg(f"N{m}", rolled(strip(f"Engine {m} nozzle", nac(1, c), nac(2, c), "noz", (c[0]+39, c[1], c[2]), side=FRONT, h=4), 6))
            y = abs(c[1]); le, ch, *_ = wing(y); zt = c[2]+13.9; q = [wpt(y, .02), wpt(y, .3)]
            o = [(c[0]+8, c[1], zt), (c[0]+18, c[1], zt+3.4), side(q[0], s), side(q[1], s), (c[0]+30, c[1], zt+.4)]
            py = Piece(f"Engine {m} pylon", "wing"); f = py.add(o if normal([np.array(t, float) for t in o])[1] > 0 else o[::-1]); g = py.hinge(f, o, (0, -1, 0), o[0], o[1])
            for t in (f, g): py.edge_tab(t, o[2], o[3], h=5, text="wing"); py.edge_tab(t, o[4], o[0], h=4, text=f"M{m}")
            reg(f"Y{m}", py)
            label(pieces[f"W{1 if e == 0 else 2}{L}"], side(wpt(y-6, .2), s), (1, 0, 0), str(m), 12)
        label(pieces["A4"], (225, s*WB, -11), (-s, 0, 0), f"{word.upper()} WING", 7)
    # ---- wing beam: one strip folded into 10 layers, glued, then cut out once
    T = YE-1; H = 14; J = [(-T, beamz(T)), (-WB, beamz(WB)), (WB, beamz(WB)), (T, beamz(T))]; J += [(y, z+BH) for y, z in J[::-1]]
    zb = beamz(0)-(H-(beamz(T)+BH-beamz(0)))/2; X = T+4; Jp = [(y, z-zb) for y, z in J]
    pc, to = flat("K", f"Wing beam: fold into {LAYERS} layers, glue, then cut out the shape", R(-X, -(LAYERS-1)*H, X, H), XJ, [Jp], LAYERS, [((-X, -k*H), (X, -k*H)) for k in range(0, LAYERS-1, 2)], [((-X, -k*H), (X, -k*H)) for k in range(1, LAYERS-1, 2)], Polygon(J).area)
    pc.lines = [to([(y, beamz(0)-zb), (y, beamz(0)+BH-zb)]) for y in (-WB, WB)]
    for dx in (-.8, .8):
        b = Piece("beam", "spar"); q = [(XJ+dx, y, z) for y, z in J]; b.add(q if normal([np.array(t, float) for t in q])[0]*dx > 0 else q[::-1]); SHOW[f"beam{dx}"] = b.finish()
    # ---- tail: two skins with two core layers between them
    for key, nm, up in (("H1", "Tailplane, top skin", 1), ("H2", "Tailplane, bottom skin", -1)):
        h = Piece(nm, "hstab"); r = [tailpt(x, y) for x, y in TAILX]; l = [tailpt(x, -y) for x, y in TAILX]
        f = h.add(r if normal([np.array(t, float) for t in r])[2]*up > 0 else r[::-1]); h.hinge(f, l, (0, 0, up), r[0], r[-1])
        h.folds, h.valleys = (h.folds+h.valleys, []) if up < 0 else ([], h.folds+h.valleys); reg(key, h)
    core = Polygon(TAILX + [(x, -y) for x, y in TAILX[::-1]]).buffer(-5, join_style=2); q = list(core.simplify(.05).exterior.coords)[:-1]; mid = core.intersection(LineString([(0, 0), (900, 0)])).coords
    for k in (1, 2): flat(f"C{k}", f"Tailplane core, layer {k}", q, core.centroid.x, folds=[tuple(mid)])
    F = [(464, 0, topz(464)), (577.5, 0, 149), (605.5, 0, 149), (560, 0, topz(560)), (492, 0, topz(492))]
    v = Piece("Fin", "fin"); f = v.add(F if normal([np.array(t, float) for t in F])[1] > 0 else F[::-1]); g = v.hinge(f, F, (0, -1, 0), F[0], F[1])
    for t in (f, g): v.edge_tab(t, F[3], F[4], h=7, text="body"); v.edge_tab(t, F[4], F[0], h=7)
    reg("F", v)
    q = Polygon([(p[0], p[2]) for p in F]).buffer(-5, join_style=2); G = [V(p[0], p[2]) for p in F]; q = Polygon([G[0]-unit(G[1]-G[0])*30, G[1], G[2], G[3]-unit(G[2]-G[3])*30]).buffer(-5, join_style=2).intersection(Polygon(G).buffer(-.5, join_style=2)).simplify(.05)
    # the cores go down through a slot in A6 and stand on the tailplane: one foot to each side
    x0, x1, zf, ft = 506, 546, TZ+.5, 8
    assert x1 < 550 and np.interp(x1, [f[0] for f in FUS], [f[1] for f in FUS]) > ft+2
    leg = Polygon([(x0, zf), (x0, topz(x0)+4), (x1, topz(x1)+4), (x1, zf), (x1-2, zf-ft), (x0+2, zf-ft)]); q = unary_union([q, leg]); assert q.geom_type == "Polygon"
    for k in (3, 4):
        pc, to = flat(f"C{k}", f"Fin core, layer {k-2}", list(q.exterior.coords)[:-1], q.centroid.x, **{"folds" if k == 3 else "valleys": [((x0, zf), (x1, zf))]})
        foot(pc, to, (x0+x1)/2, zf-ft/2-1, 6)
    T = [[(x0, 0, topz(x0)), (x1, 0, topz(x1)), (x1, 0, zf), (x0, 0, zf)], [(x0, 0, zf), (x1, 0, zf), (x1-2, ft, zf+.8), (x0+2, ft, zf+.8)]]
    for s in (1, -1): SHOW[f"leg{s}"] = chain("leg", "spar", [[side(p, s) for p in q_] for q_ in T], [(0, s, 0), (0, 0, 1)]).finish()

def mass():
    """weight and centre of gravity of everything except the nose weight"""
    m = mx = 0
    for k, pc in pieces.items():
        if k in where: a, x = where[k]
        else:
            A = [Polygon(f.p2).area for f in pc.faces]
            x = sum(a*np.mean(np.array([Polygon(f.p2).centroid.x*f.U[0] + Polygon(f.p2).centroid.y*f.V[0] + f.O[0]])) for a, f in zip(A, pc.faces))/sum(A)
            a = pc.shape.area*GSM*GLUE
        m += a; mx += a*x
    return m, mx/m

def balance():
    cam = lambda t: float(np.interp(t, [p[0] for p in PROF], [p[1]/2 for p in PROF]))
    W = [(y, wing(y)[0], wing(y)[1], wpt(y, 0)[2], wing(y)[3], cam) for y in (0, WB, 80, 140, YK, 260, YT)]
    flat = lambda t: 0.
    ch = lambda y: (np.interp(y, [0, 22, 122, 126], [504, 521.4, 584, 604]), np.interp(y, [0, 14, 126], [550, 550, 604]))
    T = [(y, ch(y)[0], max(ch(y)[1]-ch(y)[0], 4), tailpt(ch(y)[0], y)[2], TINC, flat) for y in (0, 14, 22, 70, 121, 125)]
    ys = np.linspace(0, YT, 400); c = np.array([wing(y)[1] for y in ys]); S = 2*np.trapezoid(c, ys); mac = 2*np.trapezoid(c*c, ys)/S
    run = flight.solve([flight.lattice(W), flight.lattice(T, 3, 14)], S, 0.)
    (l0, m0, _), (l1, m1, _) = run(0), run(4)
    d = np.radians(4); a = (l1-l0)/d
    vol = sum((FUS[i+1][0]-FUS[i][0])*(FUS[i][1]*(FUS[i][2]-FUS[i][3]) + FUS[i+1][1]*(FUS[i+1][2]-FUS[i+1][3]))/2*math.pi/2 for i in range(len(FUS)-1))
    mb = 2*.87*vol/S                                # nose-up moment of the fuselage (slender body)
    np_ = -((m1-m0)/d + mb)/a; m, xm = mass(); xw = 28
    CLT = .5; al = np.degrees((CLT-l0)/a); cm = m0 + (m1-m0)*al/4 + mb*np.radians(al); xtrim = -cm/CLT
    BAL.update(S=S, mac=mac, np=np_, m=m, xm=xm, al=al, xtrim=xtrim, cla=a)
    xcg = np_ - .15*mac; w = m*(xm-xcg)/(xcg-xw); BAL.update(xcg=xcg, w=w, tot=m+w, v=math.sqrt(2*(m+w)*1e-3*9.81/(1.225*S*1e-6*CLT)), xtrim=xtrim)
    return BAL

# ---- colours and markings ----------------------------------------------------------
def R(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def disc(cx, cy, r): return [(cx+r*math.cos(k*math.pi/18), cy+r*math.sin(k*math.pi/18)) for k in range(36)]
FOOT = [("top", dict(pts=R(506, -8, 548, 8), closed=False, stroke="#000000", w=.2)), ("top", dict(pts=[(506, -8), (506, 8)], closed=False, stroke="#000000", w=.2))]     # where the fin stands on H1
def guides():
    """marks that show where things go; the same for every paint scheme"""
    ln = lambda *p, w=.2: dict(pts=list(p), closed=False, w=w, stroke="#000000"); xb = BAL["xcg"]; z0, z1 = BAL["slot"]
    F = [("side", dict(pts=[(p[0], p[2]) for p in (wpt(WB, *q) for q in PROF)], fill="#F1F3F3", stroke="#000000", w=.25))]
    F += [("side", dict(pts=R(XJ-1.1, z0, XJ+1.1, z1), fill="#FFFFFF", stroke="#000000", w=.35)), ("side", dict(pts=[(xb, -24), (xb-3, -29.5), (xb+3, -29.5)], fill="#FFE14D", stroke="#000000", w=.2))]
    F += [("side", ln((492, TZ+2.6), (551, TZ+1.5), w=.5))]                                    # slot for the tailplane
    F += [("top", ln((464, y), (560, y), w=.2)) for y in (-6.5, 6.5)] + [("top", ln((464, 0), (492, 0), w=.2)), ("top", ln((492, 0), (548, 0), w=.5))] + [("top", ln((x-5, 0), (x+5, 0), w=.4)) for x in (18, 60, 170, 350)]
    W = []
    for s in (1, -1):
        q = lambda y, f, dx=0: (wing(y)[0]+f*wing(y)[1]+dx, s*y)
        for y in (WB+7, YK-3, YK+3, 306): a = q(y, .28); W += [("bot", ln((a[0]-2.5, a[1]), (a[0]+2.5, a[1]))), ("bot", ln((a[0], a[1]-2.5), (a[0], a[1]+2.5)))]
        for y in (WB+3, YE): W += [("bot", ln((XJ-2.5, s*y), (XJ+2.5, s*y))), ("bot", ln((XJ, s*(y-2.5)), (XJ, s*(y+2.5))))]
        for _, y, _ in ENG: W.append(("bot", ln(q(y, .02), q(y, .3), w=.35)))
    return F, W
def structure():
    """plain paper for hidden parts; joiners get the top mark"""
    for pc in pieces.values():
        if pc.comp in ("joint", "spar", "core"):
            for f in pc.faces:
                f.fill = "#FFFFFF" if pc.comp != "joint" else "#F4F1EA"
                if pc.comp == "joint": mark(f, "top", [(0, 0), (700, 0)], closed=False, stroke="#000000", w=.4)
        if pc.comp in ("spar", "core"):               # number on the hidden parts themselves
            k = next(k for k, q in pieces.items() if q is pc); g = max(pc.faces, key=lambda f: Polygon(f.p2).area); P = Polygon(g.p2).buffer(-3).representative_point() if k[0] in "CR" else None
            if P: pc.marks.append((P.x, P.y-1, k, 8, 0))
    for b in SHOW.values():
        for f in b.faces: f.fill = "#E9C46A"

def paint():
    base = dict(fus=WHITE, tailend=WHITE, wing=WINGC, eng=TEAL, noz=GREY, hstab=WINGC, fin=TEAL)
    ln = lambda *p, w=.15: dict(pts=list(p), closed=False, w=w)
    xb = BAL["xcg"]; F = []
    for x in np.arange(110, 452, 5.3): F.append(("side", dict(pts=R(x, 17.6, x+1.7, 20), fill=GLASS, stroke=None)))
    for x in np.arange(64, 428, 5.3): F.append(("side", dict(pts=R(x, .6, x+1.7, 3), fill=GLASS, stroke=None)))
    for x in (56, 160, 330, 432): F.append(("side", dict(pts=R(x-4.6, -3.5, x+1, 7), fill=WHITE, w=.2)))
    for x in (178, 372): F.append(("side", dict(pts=R(x-3.2, 14, x+2.4, 24), fill=WHITE, w=.2)))
    F += [("side", dict(pts=[(23, 3), (35, 4.5), (36.5, 10.5), (23, 9)], fill=GLASS, stroke=None)), ("top", dict(pts=R(20.5, -12, 26.5, 12), fill=GLASS, stroke=None)), ("top", ln((20, 0), (27, 0), w=.5) | dict(stroke=WHITE))]
    F += [("side", dict(pts=[(0, -16), (120, -11), (300, -5.5), (300, -6.5), (120, -13.5), (0, -20)], fill=CORAL, stroke=None))]
    F += [("side", dict(pts=[(428, -45), (520, 45), (620, 45), (620, -45)], fill=TEAL, stroke=None)), ("side", dict(pts=[(416, -45), (508, 45), (514, 45), (422, -45)], fill=CORAL, stroke=None)), ("side", dict(pts=[(424, -45), (516, 45), (519, 45), (427, -45)], fill=SUN, stroke=None))]
    for v, x in (("top", 505), ("bot", 440)):
        F += [(v, dict(pts=R(x-12, -9, x-6, 9), fill=CORAL, stroke=None)), (v, dict(pts=R(x-4, -9, x-1, 9), fill=SUN, stroke=None)), (v, dict(pts=R(x, -9, 620, 9), fill=TEAL, stroke=None))]
    GF, GW = guides(); F += GF
    M = dict(fus=F, tailend=F, wing=[], hstab=[], fin=[], eng=[("side", dict(pts=R(-1, -99, 0, 99)))], noz=[])
    for s in (1, -1):
        w = lambda y, f: (wing(y)[0]+f*wing(y)[1], s*y)
        for v in ("top", "bot"):
            M["wing"] += [(v, ln(w(36, .13), w(328, .13))), (v, ln(w(36, .72), w(YK, .72), w(328, .7)))] + [(v, ln(w(y, .72), w(y, 1)) ) for y in (75, 118, 160, 215, 262, 300)] + [(v, ln(w(y, 0), w(y, .13))) for y in (80, 126, 170, 215, 262)]
        M["wing"] += [("bot", dict(pts=[(xb, s*42), (xb+6, s*36), (xb+6, s*48)], fill=SUN, w=.2)), ("top", dict(pts=[w(312, 0), w(332, 0), w(332, 1), w(312, 1)], fill=TEAL, stroke=None))]
        e = lambda y, f: (np.interp(y, [0, 22, 122, 126], [504, 521.4, 584, 604])*(1-f) + np.interp(y, [0, 14, 126], [550, 550, 604])*f, s*y)
        for v in ("top", "bot"): M["hstab"] += [(v, ln(e(26, .72), e(120, .72))), (v, ln(e(26, .72), e(26, 1))), (v, ln(e(20, 0), e(20, 1), w=.12))]
    M["fin"] = [("side", dict(pts=[(455, 20), (577.5-26, 150), (577.5-17, 150), (464, 20)], fill=CORAL, stroke=None)), ("side", dict(pts=disc(562, 96, 15), fill=SUN, stroke=None))]
    M["fin"] += [("side", dict(pts=[(530, 80), (533, 86), (540, 88), (546, 94), (556, 93), (562, 88), (572, 89), (577, 84), (590, 84), (590, 80)], fill=WHITE, stroke=None)), ("side", ln((545, 40), (594, 146)))]
    M["wing"] += GW; M["hstab"] += FOOT; M["eng"] = []; structure()
    for x, _, _ in ENG: M["eng"] += [(v, dict(pts=R(x-1, -300, x+3, 300), fill=GREY, stroke=None)) for v in ("side", "top", "bot")]
    for pc in pieces.values():
        if pc.comp not in base: continue
        for f in pc.faces:
            f.art = []; f.fill = base[pc.comp]
            if pc.comp == "eng":
                e = ENG[0] if abs(f.p3[0][1]) < 170 else ENG[1]; x = e[0]
                for v in ("side", "top", "bot"): mark(f, v, R(x-1, -300, x+3, 300), fill=GREY, stroke=None)
                continue
            for v, kw in M.get(pc.comp, []): mark(f, v, **kw)

BODY = ["A3", "A4", "A5"]; JOIN = ["J2", "J3", "J4"]; WB_ = ["W1L", "W2L", "W1R", "W2R"]; WT = ["U1L", "U2L", "U1R", "U2R"]
SPAR = [f"{a}{b}" for b in "LR" for a in ("S1", "S2", "P")]; TAIL = ["A6", "H1", "H2", "F"]; NOSE = ["A1", "A2"]; ENGS = [f"{a}{i}" for i in range(1, 5) for a in "MNY"]
ORDER = "A4 A5 U1R U1L H2 W1R F H1 K C2 C3 A2 W2L U2R N2 W2R J4 J1 U2L S1R W1L C4 DL A3 J2 DR J3 C1 M2 N1 S1L N3 M1 M4 N4 S2L S2R RR RL M3 A1 Y2 Y1 Y4 A6 PL PR Y3".split()                                        # packing order found by trying many
def items(new, old=(), move={}):
    def it(k, o):
        d = V(*move.get(k, (0, 0, 0))); return ((pieces.get(k) or SHOW[k]), (lambda p: p+d), o)
    return [it(k, True) for k in old] + [it(k, False) for k in new]

def steps():
    b = BAL; beam = [k for k in SHOW if k[0] == "b"]; legs = [k for k in SHOW if k[0] == "l"]; wing_all = WB_+WT; mm_ = lambda y, f: f"{f*wing(y)[1]:.0f} mm"; root = wing(WB)[0]
    return [
    ("Roll the body tubes", BODY+["DL", "DR"], items(BODY, move=dict(A3=(-45, 0, 0), A5=(45, 0, 0))), (35, 20),
     "Do not fold the tubes: roll the paper over a table edge until it curls by itself. First cut the wing slot on both sides of A4. Fold each side plate D in two, glue it flat and cut its slot open. Glue the plates on the back of A4 with the slots on top of each other, UP towards the windows. Then glue the long seams of A3, A4 and A5: the flap goes inside. Hold each seam against a ruler lying inside the tube."),
    ("Join the body", JOIN, items(BODY+JOIN, move=dict(A3=(-70, 0, 0), J2=(-35, 0, 0), J3=(35, 0, 0), A5=(75, 0, 0), J4=(115, 0, 0))), (35, 20),
     "Each joiner J is a ring that sits inside both tubes. Close the rings and let them dry. J2: glue it into the front of A4 up to its middle line. J3: glue its smooth half into the back of A4, up to the fold. J4: the same in the back of A5. Let them dry: now the tube ends are firm. Then put glue on the part that sticks out, slide the next tube over it and turn until the black marks on top meet. Press from the outside, a joint at a time."),
    ("Make the wing beam", ["K"], items(beam, ["A4"]), (35, 24),
     f"Fold strip K like an accordion into {LAYERS} layers and glue all the layers together. Dry it flat under heavy books: it becomes as hard as card. Then cut out the shape once, through all the layers, with several light cuts. Push the beam through the slots of A4 until the two short lines are level with the body sides. The ends point up. Glue it at both slots."),
    ("Wings: lower skins and spars", WB_+SPAR, items(WB_+SPAR), (35, 48),
     "Glue W2 to W1 on a flat table. Prick a pin through the small crosses, so that you see them inside the wing. Spars S: fold each one into an upside-down T, glue the two middle layers together and glue the feet along the line of crosses at the front. S2 goes over the end of S1. Fold pocket P into a small tunnel round the wing beam, without glue on the beam, and glue its feet on the other two crosses. The open end is at the root."),
    ("Wings: upper skins and ribs", WT+["RL", "RR"], items(WT, WB_), (35, 34),
     "Glue U2 to U1 and make the two long folds gently. Glue U to W along the front edge and let it dry. Then put glue on top of the spars, close the wing and glue the back edge, flat on the table. Fold the root flaps in. Put glue on them and stand the wing on rib R on the table until it is dry. The slot of the rib must line up with the pocket: test it with the beam."),
    ("Put the wings on", [], items(wing_all, BODY+beam), (15, 14),
     f"The place of each wing is drawn on A4. Slide the wing over the beam as a test: the rib must cover the drawing exactly. Then put glue on the beam and on the whole rib, slide the wing on and press it to the body for two minutes. Do the other side. Both wing tips must be equally high, about {302*math.tan(math.radians(5)):.0f} mm above the roots. Let it dry with books under the tips."),
    ("Tail", TAIL+["C1", "C2", "C3", "C4"], items(TAIL+legs, BODY+wing_all, dict(A6=(85, 0, 0))), (140, 30),
     "Tailplane: glue H2, C1, C2, H1 into a sandwich. Bend each tip 13 mm up and dry it under books. Fin: glue C3 and C4 together, but not their feet, and glue F around them, flaps free. Fold one foot to each side and glue both feet in the box drawn on H1. Hold the fin upright until it is dry. Roll A6 and cut its three thick lines from the front edge. Slide the whole tail into these slots until it stops, and glue it. Slide A6 over J4. Last, glue the fin flaps down between the thin lines."),
    ("Engines", ENGS, items(ENGS, BODY+wing_all+TAIL), (35, 8),
     "Roll cowl M and nozzle N and glue them together. Leave them open, so that the air flows through. Fold pylon Y double and glue it on the seam-free side of its engine. The lines with the numbers 1 to 4 under the wings show where each pylon goes. The engines point straight ahead."),
    ("Nose and balance", NOSE+["J1"], items(NOSE+["J1"], BODY+wing_all+TAIL+ENGS, dict(A1=(-55, 0, 0), A2=(-40, 0, 0), J1=(-18, 0, 0))), (35, 20),
     f"Close cone A1 and ring A2. Bend the front flaps of A2 in and glue A1 on them: press from the inside, through the open back. Glue the flaps of J1 into the back of A2. Press about {b['w']:.0f} g of clay into the tip. Now the nose is a plug: slide it into A3 WITHOUT glue. Rest the wings on two fingertips at the yellow triangles, {b['xcg']-root:.0f} mm behind the front of the wing root. The plane must hang level or very slightly nose down. Change the clay until it does. Glue the nose after good test flights."),
    ]

FLY = ["Go outside on a calm day, over long soft grass, or use a sports hall. Even light wind is too much.",
    "Hold it under the body, just behind the balance point. Push it forwards smoothly, level or slightly downwards, like a dart. Never throw it upwards.",
    "Change only one thing at a time and make very small bends."]
FIX = [("Nose rises, stops, then drops", "Add a little clay to the nose, or bend the back edge of the tailplane down 1 mm."), ("Dives straight down", "Bend the back edge of the tailplane up 1 mm. If that is not enough, remove a little clay."),
    ("Turns to one side", "Look from behind for a twisted wing and straighten it. Then bend the back edge of the fin 1 mm away from the turn."), ("Rolls over", "Check that both wing tips are equally high, and that no wing is twisted."), ("Engines come loose", "Fly without them and balance again. Put them back for display.")]

SIZE = "60 cm long, 66 cm wingspan, 18 cm tall."
NAMES = [("A1-A6", "body tubes"), ("J1-J4", "joiners inside the body"), ("D", "side plates inside A4"), ("K", "wing beam"), ("W", "lower wing skins"), ("U", "upper wing skins"), ("S", "wing spars"), ("P", "pockets for the beam"), ("R", "wing root ribs"), ("H", "tailplane skins"), ("F", "fin"), ("C", "cores for the tailplane (C1, C2) and fin (C3, C4)"), ("M N Y", "engine cowls, nozzles, pylons")]
EVERY = NOSE+BODY+WB_+WT+TAIL+ENGS
def paper_note(b): return f"With 80 g paper it is softer and needs only about {b['w']*80/PAPER:.0f} g of clay: always trust the balance test."
REF, AREA = "front of the wing root", "Wing area"
PUSH, TOOLS = "so it needs a firm, smooth push", "scissors, craft knife, steel ruler, a pin, and white glue in thin layers"
CALC = "Calculated for this model (not yet flown)"
GLIDE = "Expected glide from shoulder height: very roughly 6 to 10 m."
def main():
    build(); balance(); paint(); b = BAL; I0 = 5
    for k, pc in pieces.items(): pc.label = f"{k}  {pc.name}"
    plates = pack([pieces[k] for k in sorted(pieces, key=lambda k: ORDER.index(k) if k in ORDER else -1)], gap=1.8, cell=2.)      # all parts together: small ones fill the gaps
    key = {id(pc): k for k, pc in pieces.items()}; page = {key[id(t[0])]: n for n, pg in enumerate(plates, I0+1) for t in pg}
    total = I0 + len(plates); every = EVERY; ST = steps()
    for colour, tag in ((True, "coloured"), (False, "to-colour-in")):
        out = HERE / f"{FILE}-{tag}.pdf"; c = canvas.Canvas(str(out), pagesize=(PW*mm, PH*mm)); c.setTitle(f"{TITLE} ({tag})"); acc = TEAL if colour else "#000000"
        picture(c, items(every), (35, 24), 105, 57, 184, 118, colour, 9)
        picture(c, items(every), (.01, 89.9), 226, 8, 62, 43, colour, 14)
        text(c, 14, 188, TITLE, 28, "Helvetica-Bold", acc); text(c, 14, 180, SUB, 12); text(c, 14, 174.5, INSPIRED, 8); text(c, 287, 201, cover_line(HERE), 8, align="r")
        y = 168
        def head(t):
            nonlocal y; text(c, 14, y, t, 11, "Helvetica-Bold", acc); y -= 5.5
        def body(L):
            nonlocal y
            for l in L: y = para(c, 14, y, l, 88) - .8
            y -= 3
        head("Size"); body([SIZE, f"{len(pieces)} parts on {len(plates)} pages. Print every page once. Flying weight about {b['tot']:.0f} g."])
        head("You need"); body([f"Paper: A4 printing paper, {PAPER} g, for all pages. Nothing else is needed to make it strong.", f"About {b['w']:.0f} g of modelling clay for the nose.", f"Tools: {TOOLS}."])
        head("Before you start"); body(["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."] + ([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."]) + ["Grey flaps and white parts are hidden inside. The number on a flap names the part it goes into. '< nose side' shows which way is forwards.", "L and R are the pilot's left and right.", paper_note(b)])
        legend(c, 118, 26); c.showPage()
        for p in range(3):
            text(c, 10, 201, f"{TITLE}   {p+2}/{total}   Building steps", 11, "Helvetica-Bold", acc)
            for i in range(4):
                n = p*4+i; x, y = 10+141*(i % 2), 104-96*(i//2)
                if n < len(ST):
                    h, need, its, view, words = ST[n]; step_box(c, x, y, 136, 92, n+1, h, words, its, view, colour, acc)
                    if need: text(c, x+132, y+84, "page " + ", ".join(str(q) for q in sorted({page[k] for k in need})), 8, align="r")
            if p == 2:                                   # parts list
                text(c, 155, 192, "Where to find the parts", 13, "Helvetica-Bold", acc)
                names = NAMES
                y = 183
                for a, t in names:
                    text(c, 155, y, a, 10, "Helvetica-Bold"); text(c, 173, y, t, 10); y -= 5.6
                y -= 5
                for n, pg in enumerate(plates, I0+1):
                    text(c, 155, y, f"Page {n}", 10, "Helvetica-Bold"); y = para(c, 173, y, ", ".join(sorted(key[id(t[0])] for t in pg)), 112, 10, 5) - .8
                assert y > 8, "parts list too long"
            c.showPage()
        text(c, 10, 201, f"{TITLE}   5/{total}   First flights", 11, "Helvetica-Bold", acc)
        y = 188
        for i, l in enumerate(FLY, 1): text(c, 14, y, str(i), 15, "Helvetica-Bold", acc); y = para(c, 22, y, l, 118, 10, 5) - 3
        y -= 3; text(c, 14, y, "If it does not fly straight", 13, "Helvetica-Bold", acc); y -= 8
        for a, q in FIX: text(c, 14, y, a, 10, "Helvetica-Bold"); y = para(c, 14, y-5, q, 126, 10, 5) - 3
        picture(c, items(every), (0.01, 89.9), 150, 74, 138, 112, colour, 10)
        x = 152; text(c, x, 66, CALC, 13, "Helvetica-Bold", acc); y = 59
        for l in (f"Weight with clay: about {b['tot']:.0f} g with {PAPER} g paper.   {AREA}: {b['S']/100:.0f} square cm.", f"Balance point: {b['xcg']-wing(WB)[0]:.0f} mm behind the {REF}.", f"Gliding speed: about {b['v']:.0f} m/s ({b['v']*3.6:.0f} km/h), {PUSH}.", GLIDE, "Your paper, glue and clay will differ a little, so trust the balance test, not the weight."): y = para(c, x, y, l, 134, 10, 5) - 1.5
        c.showPage()
        for n, pg in enumerate(plates, I0+1): parts_page(c, TITLE, "Parts", n, total, pg, colour)
        c.save(); export_png(out, HERE / f"png-{tag}")
        print(out.name, total, "pages,", len(pieces), "parts; fit and overlap checks passed;", {k: round(float(v), 1) for k, v in b.items() if k != "slot"})

if __name__ == "__main__":
    main()
