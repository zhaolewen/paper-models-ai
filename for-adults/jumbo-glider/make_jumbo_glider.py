# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Small jumbo-jet glider, inspired by the Boeing 747, 1:200, for ordinary 80 g paper. Run: uv run make_jumbo_glider.py
Built with the tools of the Double-Deck Glider; the shape, parts and steps here are its own."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "double-deck-glider"), str(HERE.parent / "shared")]
import make_double_deck_glider as m
from make_double_deck_glider import *
HERE = Path(__file__).resolve().parent

WHITE, BLUE, SKYB, YELL, WINGC, GLASS, GREY = "#FBFBFA", "#1F4E8C", "#7DB4DC", "#F5C23B", "#D5DBE0", "#22323B", "#AEB7BD"
# ---- shape: replaces the numbers of the Double-Deck Glider ---------------------------------------
WB, YT = 16.2, 160
FUS = [(0, 0, -6, -6, 0), (13, 10, 8, -16, 0), (40, 15, 25.5, -19.5, 0), (118, WB, 19.5, -20, 1), (225, WB, 19.5, -20, 1), (285, 10.5, 17.5, -7.5, 0), (345, 1.8, 13, 8.5, 0)]
def wing(y):
    d = max(y, WB)-WB; return 124+.84*d, np.interp(y, [WB, YT], [77, 23]), -7.4+d*math.tan(math.radians(6)), np.interp(y, [WB, YT], (3.2, .8))
m.PAPER, m.GSM, m.WB, m.FUS, m.wing = 80, 80e-6, WB, FUS, wing
m.BOXY = [(1, -1), (1, -12.8), (.8, -17.8), (.3, -20)]
wpt, ring, topz, thick = m.wpt, m.ring, m.topz, m.thick
B0, B1, ARM, LAYERS = 151.5, 168.5, 26, 10          # wing beam: a flat strip from x = B0 to B1, going ARM into each wing
TZ, TINC, TDIH = 6.5, 0.0, 5
TAILX = [(294, 0), (342.4, 55), (354, 55), (331, 7), (331, 0)]
def tailpt(x, y): return (x, y, TZ + abs(y)*math.tan(math.radians(TDIH)) - (x-312)*math.tan(math.radians(TINC)))
ENG = [(149, 62), (187, 108)]
def nac(i, c): x, r = [(0, 6.8), (27, 5.4)][i]; return [(c[0]+x, c[1]+r*math.cos(math.radians(18+36*k)), c[2]+r*math.sin(math.radians(18+36*k))) for k in range(10)]
def engine(e, s): x, y = ENG[e]; return (x, s*y, wpt(y, .1)[2]-10)
def low(x): f = (x-wing(WB)[0])/wing(WB)[1]; return wpt(WB, f)[2]            # underside of the wing root
def slot(pad=.3): return [(B0-pad, low(B0)+.1), (B1+pad, low(B1)+.1), (B1+pad, low(B1)+1.6), (B0-pad, low(B0)+1.6)]
def gap(pc, P, half, text):
    """opening in the root flaps for the wing beam"""
    P = V(*P); f = min(pc.faces, key=lambda f: abs(np.dot(P-f.O, f.n)) + 50*Polygon(f.p2).distance(Point(f.flat(P))))
    t = min((t for t in pc.tabs if t["text"] == text), key=lambda t: LineString([t["p"], t["q"]]).distance(Point(f.flat(P))))
    p, q = np.array(t["p"]), np.array(t["q"]); n = np.linalg.norm(q-p); d = np.dot(np.array(f.flat(P))-p, q-p)/n; pc.tabs.remove(t); pc.folds.remove((t["p"], t["q"]))
    for a, b in ((0, d-half), (d+half, n)):
        if b-a > 3: pc.tab(tuple(p+(q-p)*a/n), tuple(p+(q-p)*b/n), h=t["h"], text=text)

def build():
    pieces.clear(); where.clear(); SHOW.clear()
    for i in range(6):
        c = ((FUS[i][0]+FUS[i+1][0])/2, 0, (FUS[i][2]+FUS[i][3]+FUS[i+1][2]+FUS[i+1][3])/4)
        pc = strip(["Nose tip", "Nose", "Front body", "Middle body", "Rear body", "Tail end"][i], [(0, 0, -6)]*16 if i == 0 else m.fus(i), m.fus(i+1), "tailend" if i >= 4 else "fus", c, front="A1" if i == 1 else "", side=FRONT, h=5)
        reg(f"A{i+1}", rolled(pc, 5 if i < 2 else 7))
    for k, (a, b, fr, re, nm) in enumerate(((40, 50, "A2", "", "nose to A3"), (109, 127, "", "", "A3 to A4"), (215, 225, "", "A5", "A4 to A5"), (275, 285, "", "A6", "A5 to A6")), 1):
        pc = rolled(strip(f"Joiner, {nm}", ring(a, .3), ring(b, .3), "joint", ((a+b)/2, 0, 0), front=fr, rear=re, side=FRONT, h=6), 6)
        if k == 2:
            M = ring(118, .3)
            for u, v in zip(M, M[1:]+M[:1]):
                f = min(pc.faces, key=lambda f: np.linalg.norm(np.mean(f.p3, axis=0)-(V(*u)+V(*v))/2)); f.art.append(([f.flat(V(*u)), f.flat(V(*v))], None, "#000000", .2, False))
        reg(f"J{k}", pc)
    for s, L in ((1, "R"), (-1, "L")):
        word = "right" if s > 0 else "left"; P5 = [(1, 0)] + PROF
        w = strip(f"Wing, {word}: folded round the front edge", [side(wpt(WB, *p), s) for p in P5], [side(wpt(YT, *p), s) for p in P5], "wing", side(wpt(85, .4, .02), s), closed=False, front=f"R{L}", side="back edge", h=5, hf=4)
        f = (160-wing(WB)[0])/wing(WB)[1]
        gap(w, side(wpt(WB, f), s), 10, f"R{L}"); gap(w, side(wpt(WB, f, thick(f)), s), 10, f"R{L}"); reg(f"W{L}", w)
        y0, y1 = WB+38, 142; b0, b1 = [wpt(y, .28)+[0, 0, .1] for y in (y0, y1)]; t0, t1 = [b+[0, 0, .08*wing(y)[1]-.5] for b, y in ((b0, y0), (b1, y1))]; g = unit(np.cross(b1-b0, V(0, 0, 1)))*4; g = g if g[0] > 0 else -g
        Q = [[b0-g, b1-g, b1, b0], [b0, b1, t1, t0], [t0, t1, b1, b0], [b0, b1, b1+g, b0+g]]
        reg(f"S{L}", chain(f"Spar, {word}", "spar", [[tuple(side(p, s)) for p in q] for q in Q], [(0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, 0, 1)]))
        SHOW[f"low{L}"] = chain("lower side", "spar", [[tuple(side(wpt(y, f), s)) for y, f in ((WB, 0), (WB, 1), (YT, 1), (YT, 0))]], [(0, 0, 1)]).finish()
        w = B1-B0+.8; flat(f"P{L}", f"Beam pocket, {word}", R(0, 0, 2*w+6, ARM+1), 160, folds=[((w, 0), (w, ARM+1)), ((2*w, 0), (2*w, ARM+1))])
        rib = [wpt(WB, *p) for p in PROF]; o = Polygon([(-s*p[0], p[2]) for p in rib]).buffer(-.2, join_style=2)
        flat(f"R{L}", f"Wing root rib, {word}", list(o.exterior.coords)[:-1], 160, [[(-s*x, z) for x, z in slot()]])
        z0, z1 = -12.6, -1.4; H = slot(); x = 160
        pc, to = flat(f"D{L}", f"Side plate, {word} (inside A4)", R(-32, 2*z0-z1, 32, z1), 160, [[(s*(a-x), z) for a, z in H], [(s*(a-x), 2*z0-z) for a, z in H]], folds=[((-32, z0), (32, z0))])
        a = to([(-s*21, -5.5)])[0]; pc.marks.append((*a, "UP, nose side", 5.5, 0))
        for e in (0, 1):
            c = engine(e, s); n = e*2 + (1 if s < 0 else 2); y = abs(c[1]); q = [wpt(y, .02), wpt(y, .3)]
            reg(f"M{n}", rolled(strip(f"Engine {n}", nac(0, c), nac(1, c), "eng", (c[0]+13, c[1], c[2]), side=FRONT, h=5), 5))
            # pylon: a U-shaped channel, its narrow bottom is glued on the engine
            o = [(c[0]+4, c[1], c[2]+6.7), side(q[0], s), side(q[1], s), (c[0]+25, c[1], c[2]+5.7)]; o = [(a, c[1]+0*y_, z) for a, y_, z in o]
            at = lambda P, d: [(a, b+d, z) for a, b, z in P]; A, B = at(o, -1.5), at(o, 1.5)
            py = Piece(f"Engine {n} pylon", "wing"); bt = [A[0], A[3], B[3], B[0]]; f = py.add(bt if normal([np.array(t, float) for t in bt])[2] < 0 else bt[::-1])
            for P, hint in ((A, (0, -1, 0)), (B, (0, 1, 0))): g = py.hinge(f, P, hint, P[0], P[3]); py.edge_tab(g, P[1], P[2], h=4, text="wing")
            reg(f"Y{n}", py); label(pieces[f"W{L}"], side(wpt(y-5, .2), s), (1, 0, 0), str(n), 9)
        label(pieces["A4"], (146, s*WB, -6.4), (-s, 0, 0), f"{word.upper()} WING", 5)
    # beam: a strip folded into 10 layers, lying flat; no cutting needed
    X = WB+ARM; H = B1-B0
    pc, to = flat("K", f"Wing beam: fold into {LAYERS} layers and glue", R(-X, 0, X, H*LAYERS), 160, (), 1, [((-X, k*H), (X, k*H)) for k in range(1, LAYERS, 2)], [((-X, k*H), (X, k*H)) for k in range(2, LAYERS, 2)])
    pc.lines = [to([(y, 0), (y, H)]) for y in (-WB, WB)]
    zz = lambda x, y: low(x)+.7+max(0, abs(y)-WB)*math.tan(math.radians(6))
    q = lambda a, b: [(B0, a, zz(B0, a)), (B1, a, zz(B1, a)), (B1, b, zz(B1, b)), (B0, b, zz(B0, b))]
    for up in (1, -1): SHOW[f"beam{up}"] = chain("beam", "spar", [q(-X, -WB), q(-WB, WB), q(WB, X)], [(0, 0, up)]*3).finish()
    # tail
    for key, nm, up in (("H1", "Tailplane, top skin", 1), ("H2", "Tailplane, bottom skin", -1)):
        h = Piece(nm, "hstab"); r = [tailpt(x, y) for x, y in TAILX]; l = [tailpt(x, -y) for x, y in TAILX]
        f = h.add(r if normal([np.array(t, float) for t in r])[2]*up > 0 else r[::-1]); h.hinge(f, l, (0, 0, up), r[0], r[-1])
        h.folds, h.valleys = (h.folds+h.valleys, []) if up < 0 else ([], h.folds+h.valleys); reg(key, h)
    core = Polygon(TAILX + [(x, -y) for x, y in TAILX[::-1]]).buffer(-3, join_style=2); q = list(core.simplify(.05).exterior.coords)[:-1]; mid = core.intersection(LineString([(0, 0), (900, 0)])).coords
    for k in (1, 2): flat(f"C{k}", f"Tailplane core, layer {k}", q, core.centroid.x, folds=[tuple(mid)])
    F = [(268, 0, topz(268)), (322, 0, 71), (340, 0, 71), (333, 0, topz(333)), (285, 0, topz(285))]
    v = Piece("Fin", "fin"); f = v.add(F if normal([np.array(t, float) for t in F])[1] > 0 else F[::-1]); g = v.hinge(f, F, (0, -1, 0), F[0], F[1])
    for t in (f, g): v.edge_tab(t, F[3], F[4], h=5, text="body"); v.edge_tab(t, F[4], F[0], h=5)
    reg("F", v)
    G = [V(p[0], p[2]) for p in F]; q = Polygon([G[0]-unit(G[1]-G[0])*30, G[1], G[2], G[3]-unit(G[2]-G[3])*30]).buffer(-3, join_style=2).intersection(Polygon(G).buffer(-.4, join_style=2)).simplify(.05)
    x0, x1, zf, ft = 296, 324, TZ+.4, 5
    leg = Polygon([(x0, zf), (x0, topz(x0)+3), (x1, topz(x1)+3), (x1, zf), (x1-2, zf-ft), (x0+2, zf-ft)]); q = unary_union([q, leg]); assert q.geom_type == "Polygon"
    for k in (3, 4):
        pc, to = flat(f"C{k}", f"Fin core, layer {k-2}", list(q.exterior.coords)[:-1], q.centroid.x, **{"folds" if k == 3 else "valleys": [((x0, zf), (x1, zf))]})
        m.foot(pc, to, (x0+x1)/2, zf-ft/2-.8, 5)
    T = [[(x0, 0, topz(x0)), (x1, 0, topz(x1)), (x1, 0, zf), (x0, 0, zf)], [(x0, 0, zf), (x1, 0, zf), (x1-2, ft, zf+.5), (x0+2, ft, zf+.5)]]
    for s in (1, -1): SHOW[f"leg{s}"] = chain("leg", "spar", [[side(p, s) for p in q_] for q_ in T], [(0, s, 0), (0, 0, 1)]).finish()

def balance():
    cam = lambda t: float(np.interp(t, [p[0] for p in PROF], [p[1]/2 for p in PROF])); zero = lambda t: 0.
    W = [(y, wing(y)[0], wing(y)[1], wpt(y, 0)[2], wing(y)[3], cam) for y in (0, WB, 90, YT)]
    T = [(y, np.interp(y, [0, 55], [294, 342.4]), np.interp(y, [0, 7, 55], [37, 31, 11.6]), tailpt(np.interp(y, [0, 55], [294, 342.4]), y)[2], TINC, zero) for y in (0, 7, 30, 55)]
    ys = np.linspace(0, YT, 400); c = np.array([wing(y)[1] for y in ys]); S = 2*np.trapezoid(c, ys); mac = 2*np.trapezoid(c*c, ys)/S
    vol = sum((FUS[i+1][0]-FUS[i][0])*(FUS[i][1]*(FUS[i][2]-FUS[i][3]) + FUS[i+1][1]*(FUS[i+1][2]-FUS[i+1][3]))/2*math.pi/2 for i in range(6))
    M, xm = m.mass(); BAL.update(m.flight.glider([W], [T], S, mac, M, xm, 20, 2*.87*vol/S)); return BAL

FOOT = [("top", dict(pts=[(296, -5), (324, -5), (324, 5), (296, 5), (296, -5)], closed=False, stroke="#000000", w=.2))]
def paint():
    base = dict(fus=WHITE, tailend=WHITE, wing=WINGC, eng=BLUE, hstab=WINGC, fin=BLUE); xb = BAL["xcg"]
    k_ = lambda *p, w=.2: dict(pts=list(p), closed=False, w=w, stroke="#000000"); ln = lambda *p, w=.12: dict(pts=list(p), closed=False, w=w)
    fill = lambda v, pts, col, **k: (v, dict(pts=pts, fill=col, stroke=None) | k); F = []
    F += [fill("side", [(0, -30), (285, -30), (285, -9.5), (225, -14.5), (60, -14.5), (0, -9)], BLUE), fill("side", [(0, -9), (60, -14.5), (225, -14.5), (285, -9.5), (285, -8), (225, -13), (60, -13), (0, -7.4)], YELL), fill("bot", R(0, -9, 285, 9), BLUE)]
    F += [fill("side", [(240, -30), (300, 40), (400, 40), (400, -30)], BLUE), fill("side", [(236, -30), (296, 40), (299, 40), (239, -30)], YELL), fill("top", R(281, -9, 400, 9), BLUE)]
    F += [fill("side", R(x, 3, x+1.4, 5), GLASS) for x in np.arange(24, 262, 3.6)] + [fill("side", R(x, 15.2, x+1.4, 17), GLASS) for x in np.arange(40, 96, 3.6)]
    F += [("side", dict(pts=R(x-3, -1.5, x+1, 6.5), fill=WHITE, w=.15)) for x in (34, 104, 206)]
    F += [fill("side", [(26, 13.6), (34, 15.2), (34, 18.6), (28, 17)], GLASS), fill("top", R(26.5, -7, 31, 7), GLASS)]
    # places for the wings, slots, balance and joints
    F += [("side", dict(pts=[(p[0], p[2]) for p in (wpt(WB, *q) for q in PROF)], fill="#F1F3F3", stroke="#000000", w=.2)), ("side", dict(pts=slot(), fill="#FFFFFF", stroke="#000000", w=.3)), ("side", dict(pts=[(xb, -13), (xb-2.2, -17), (xb+2.2, -17)], fill="#FFE14D", stroke="#000000", w=.2))]
    zt = lambda x: TZ-(x-312)*math.tan(math.radians(TINC))
    F += [("side", k_((285, zt(285)+.8), (331.6, zt(331)+.5), w=.45))] + [("top", k_((268, y), (333, y))) for y in (-4.6, 4.6)] + [("top", k_((268, 0), (285, 0))), ("top", k_((285, 0), (326, 0), w=.45))] + [("top", k_((x-4, 0), (x+4, 0), w=.4)) for x in (13, 40, 118, 225)]
    W = []
    for s in (1, -1):
        w = lambda y, f: (wing(y)[0]+f*wing(y)[1], s*y)
        for v in ("top", "bot"): W += [(v, ln(w(20, .74), w(156, .74)))] + [(v, ln(w(y, .74), w(y, 1))) for y in (50, 90, 125)]
        W += [("top", ln(w(20, .13), w(156, .13))), fill("top", [w(146, 0), w(160, 0), w(160, 1), w(146, 1)], BLUE), fill("top", [w(143, 0), w(146, 0), w(146, 1), w(143, 1)], YELL)]
        for x, y in [w(WB+38, .28), w(142, .28)] + [(B0-.4, WB+1), (B1+.4, WB+1), (B0-.4, WB+ARM), (B1+.4, WB+ARM)]: a = (x, abs(y)*s); W += [("bot", k_((a[0]-1.6, a[1]), (a[0]+1.6, a[1]))), ("bot", k_((a[0], a[1]-1.6), (a[0], a[1]+1.6)))]
        for _, y in ENG: W.append(("bot", k_(w(y, .02), w(y, .3), w=.3)))
        W.append(("bot", dict(pts=[(xb, s*31), (xb+5, s*27), (xb+5, s*35)], fill="#FFE14D", stroke="#000000", w=.2)))
    H = []
    for s in (1, -1):
        e = lambda y, f: (np.interp(y, [0, 55], [294, 342.4])*(1-f) + np.interp(y, [0, 7, 55], [331, 331, 354])*f, s*y)
        for v in ("top", "bot"): H.append((v, ln(e(12, .7), e(52, .7))))
    st = lambda cx, cy, r: [(cx+(r if i % 2 == 0 else r*.42)*math.cos(math.pi/2+math.pi*i/5), cy+(r if i % 2 == 0 else r*.42)*math.sin(math.pi/2+math.pi*i/5)) for i in range(10)]
    fin = [fill("side", [(262, 10), (322, 78), (328, 78), (268, 10)], SKYB), fill("side", st(315, 45, 9), YELL), fill("side", st(327, 62, 3.5), WHITE), ("side", ln((322, 24), (335, 69)))]
    eng = [(v, dict(pts=R(x-1, -300, x+2.4, 300), fill=GREY, stroke=None)) for x, _ in ENG for v in ("side", "top", "bot")]
    M = dict(fus=F, tailend=F, wing=W, hstab=H+FOOT, fin=fin); structure()
    for k in ("lowL", "lowR"):
        for f in SHOW[k].faces: f.fill = "#ECECE8"
    for pc in pieces.values():
        if pc.comp not in base: continue
        for f in pc.faces:
            f.art = []; f.fill = base[pc.comp]
            if pc.comp == "eng": x = ENG[0 if abs(f.p3[0][1]) < 85 else 1][0]; [mark(f, v, R(x-1, -300, x+2.4, 300), fill=GREY, stroke=None) for v in ("side", "top", "bot")]
            for v, kw in M.get(pc.comp, []): mark(f, v, **kw)

WINGS = ["WL", "WR"]; ENGS = [f"{a}{i}" for i in range(1, 5) for a in "MY"]
def steps():
    b = BAL; beam = ["beam1", "beam-1"]; legs = ["leg1", "leg-1"]; WI = ["SL", "SR"]
    return [
    ("Roll the body tubes", BODY+["DL", "DR"], items(BODY, move=dict(A3=(-28, 0, 0), A5=(28, 0, 0))), (35, 20),
     "Do not fold the tubes: roll the paper round a thick pen until it curls by itself. First cut the wing slot on both sides of A4. Fold each side plate D in two, glue it flat and cut its slot open. Glue the plates on the back of A4 behind the wing drawings: slots on top of each other, UP towards the windows. Then glue the long seams of A3, A4 and A5, with the flap inside."),
    ("Join the body", JOIN, items(BODY+JOIN, move=dict(A3=(-42, 0, 0), J2=(-20, 0, 0), J3=(20, 0, 0), A5=(44, 0, 0), J4=(68, 0, 0))), (35, 20),
     "Each joiner J is a ring that sits inside both tubes. Close the rings and let them dry. J2: glue it into the front of A4 up to its middle line. J3: glue its smooth half into the back of A4, up to the fold. J4: the same in the back of A5. When they are dry, put glue on the part that sticks out, slide the next tube over it and turn until the black marks on top meet."),
    ("Make the wing beam", ["K"], items(beam, ["A4"]), (35, 24),
     f"Fold strip K like an accordion into {LAYERS} layers and glue all the layers together. Before the glue dries, bend both ends up a little at the short lines, 3 mm at each end, and let it dry like that. Slide the beam through the slots of A4 until the short lines are level with the body sides. Glue it at both slots."),
    ("Wings: inside", ["WL", "WR", "SL", "SR", "PL", "PR"], items(WI, ["lowL", "lowR"]), (35, 48),
     "Prick a pin through the small crosses, so that you see them on the back of the wing. Crease the wing along the front edge and make the other folds gently. Fold pocket P round the end of the beam, without glue on the beam, and close it with its flap. Glue it between the four crosses near the root. Fold spar S into an upside-down T, glue its middle together and glue its feet on the line between the other two crosses, thick end towards the root."),
    ("Wings: close them", ["RL", "RR"], items(WINGS), (35, 34),
     "Put glue on top of the spar and on the back edge flap, fold the upper side over and press the back edge flat on the table. Keep the wing free of twists. Fold the root flaps in, put glue on them and stand the wing on rib R on the table until it is dry. The slot of the rib must line up with the pocket: test it with the beam."),
    ("Put the wings on", [], items(WINGS, BODY+beam), (15, 14),
     f"The place of each wing is drawn on A4. Slide the wing over the beam as a test: the rib must cover the drawing exactly. Then put glue on the beam and on the whole rib, slide the wing on and press it to the body for two minutes. Both wing tips must be equally high, about {144*math.tan(math.radians(6)):.0f} mm above the roots. Let it dry with books under the tips."),
    ("Tail", TAIL+["C1", "C2", "C3", "C4"], items(TAIL+legs, BODY+WINGS, dict(A6=(50, 0, 0))), (140, 30),
     f"Tailplane: glue H2, C1, C2, H1 into a sandwich. Bend each tip {55*math.tan(math.radians(TDIH)):.0f} mm up and dry it under books. Fin: glue C3 and C4 together, but not their feet, and glue F around them, flaps free. Fold one foot to each side and glue both feet in the box drawn on H1. Hold the fin upright until it is dry. Roll A6 and cut its three thick lines from the front edge. Slide the whole tail into these slots until it stops, and glue it. Slide A6 over J4. Last, glue the fin flaps down between the thin lines."),
    ("Engines", ENGS, items(ENGS, BODY+WINGS+TAIL), (35, 8),
     "Roll the engines M round a pencil and leave them open, so that the air flows through. Fold pylon Y into a narrow U, glue its bottom along the top of its engine and spread the two flaps. The lines with the numbers 1 to 4 under the wings show where each pylon goes. The engines point straight ahead."),
    ("Nose and balance", NOSE+["J1"], items(NOSE+["J1"], BODY+WINGS+TAIL+ENGS, dict(A1=(-32, 0, 0), A2=(-24, 0, 0), J1=(-11, 0, 0))), (35, 20),
     f"Close cone A1 and ring A2. Bend the front flaps of A2 in and glue A1 on them: press from the inside, through the open back. Glue the flaps of J1 into the back of A2. Press about {b['w']:.1f} g of clay into the tip, a ball about {(b['w']/1.6*6/math.pi)**(1/3)*10:.0f} mm wide. Slide the nose into A3 WITHOUT glue. Rest the wings on two fingertips at the yellow triangles, {b['xcg']-wing(WB)[0]:.0f} mm behind the front of the wing root. The plane must hang level or very slightly nose down. Change the clay until it does. Glue the nose after good test flights."),
    ]

if __name__ == "__main__":
    m.INSPIRED = "Inspired by the Boeing 747. Not made or approved by Boeing."
    m.HERE, m.TITLE, m.FILE, m.SUB, m.TEAL = HERE, "Jumbo Glider", "jumbo-glider", "1:200 paper airliner that is built to glide, for adults", BLUE
    m.build, m.balance, m.paint, m.steps, m.ORDER = build, balance, paint, steps, "A4 WR K WL A3 M3 F A1 PL A5 M4 A6 H2 C3 J2 J1 Y1 H1 Y3 M2 C4 J3 DL SL C2 RR SR DR PR M1 A2 Y2 Y4 J4 RL C1".split()
    m.SIZE = "35 cm long, 32 cm wingspan, 9 cm tall."
    m.EVERY = NOSE+BODY+WINGS+TAIL+ENGS; m.GLIDE = "Expected glide from shoulder height: very roughly 5 to 8 m."
    m.paper_note = lambda b: f"With 100 g paper it is a little stronger and needs about {b['w']*1.25:.1f} g of clay. Heavier paper is hard to roll this small."
    m.NAMES = [("A1-A6", "body tubes"), ("J1-J4", "joiners inside the body"), ("D", "side plates inside A4"), ("K", "wing beam"), ("W", "wings"), ("S", "wing spars"), ("P", "pockets for the beam"), ("R", "wing root ribs"), ("H", "tailplane skins"), ("F", "fin"), ("C", "cores for the tailplane (C1, C2) and fin (C3, C4)"), ("M Y", "engines and pylons")]
    m.main()
