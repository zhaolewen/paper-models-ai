# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Electric family car, 1:20, with doors, front and tailgate that open and turning wheels, of 160 g paper. Run: uv run make_electric_crossover.py
Mm, x from the front to the back, y to the driver's right, z from the ground."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *

BLUE, BLUE2, DARK, GLASS, LINE, WHITE, RED2, GREY1, TRIM, SEAT, PALE = "#2F62A3", "#285590", "#2B2F33", "#3F4C57", "#1E3F6B", "#FFFFFF", "#C8322B", "#6A727A", "#8D959C", "#E4DFD6", "#D5DADD"
D, H = 8.4, 9.                                            # pencil tubes, holes
AX, WR, WY, WW, WA = (44.5, 188.5), 18., 31.3, 13.3, 21.5 # axles; wheels: radius, inner side, width; radius of the wheel arches
YC, YS, ZF = 30, 47, 27.                                  # half widths of the chassis and the body, height of the floor
XD, XE = 76.3, 127                                        # front and back of the door opening
XT, ZT, SL = 184, 74., 19/51                              # hinge and slope of the tailgate
ARC = [186, 155.25, 129.15, 103.05, 76.95, 50.85, 24.75, -6]
arc = lambda c: [(c+WA*math.cos(math.radians(t)), WR+WA*math.sin(math.radians(t))) for t in ARC]
Z0 = arc(0)[0][1]                                         # lower edge of the body
belt = lambda x: 51+3*(x-60)/162
PROF = [(0, 33), (9, 38), (60, 51), (113, 80.5), (150, 80), (XT, ZT), (235, 55)]
def top(x):
    for (a, p), (b, q) in zip(PROF, PROF[1:]):
        if x <= b: return p+(q-p)*(x-a)/(b-a)
yw = lambda x, z: YS+(39*(x-60)-2106*(z-51))/4620        # the windows lie in one plane that leans inwards
def octo(x, z, r, n=48): return [(x+r*math.cos(t), z+r*math.sin(t)) for t in (np.arange(n)+.5)*2*math.pi/n]

def build():
    s = Robot(file="electric-crossover", title="Electric Crossover", sub="1:20 family car with doors that open, for adults", inspired="Inspired by the Tesla Model Y. Not made or approved by Tesla.", accent=BLUE, packing=(1.8, 2.), order=ORDER)
    s.joints = dict(doorR=("z", XD, YS+.5), doorL=("z", XD, -YS-.5), front=("y", 59.7, top(59.7)+.45), gate=("y", XT+.2, ZT+.45))
    s.chains = dict(body=[], doorR=["doorR"], doorL=["doorL"], front=["front"], gate=["gate"]); B = s.block; RL = ((1, "R", "right"), (-1, "L", "left"))
    # chassis and wheels
    B("F", "Chassis", tuple([(x, -YC, 10), (x, YC, 10), (x, YC, ZF-.1), (x, -YC, ZF-.1)] for x in (14.5, 217)), DARK, "body", [], [((x, y, WR), H) for x in AX for y in (-YC, YC)], h=5)
    for i, x in enumerate(AX, 1):
        n = ("front", "back")[i-1]; s.tube(f"X{i}", f"Axle, {n}", (x, -WY-.8, WR), (x, WY+.8, WR), D, 80, "body")
        rim = [fl("side", octo(x, WR, 13), PALE), fl("side", octo(x, WR, 11.8), GREY1)]
        for k in range(5):                                # five double spokes
            t = 2*math.pi*k/5+.3; q = lambda r, w: (x+r*math.cos(t)-w*math.sin(t), WR+r*math.sin(t)+w*math.cos(t)); rim += [fl("side", [q(3, .4*e), q(12, 1*e), q(12, 3.2*e), q(3, 2*e)], PALE) for e in (1, -1)]
        rim += [fl("side", octo(x, WR, 3.4), PALE), fl("side", octo(x, WR, 1.6), GREY1)]
        for g, L, w in RL: s.round_wheel(f"W{i}{L}", f"Wheel, {n} {w}", (x, g*WY, WR), g, WW, WR, DARK, "body", rim, short=f"{n} {w}")
    # sides: the lower part, and the frame of the windows on top
    arcs = [p for c in AX for p in arc(c)]; ro = 5.5; line = lambda x, d: top(x)-d
    art = [fl("side", disc(c, WR, 24.6, 48), DARK) for c in AX]+[fl("side", R(0, 0, 240, 18), DARK), fl("side", [(XE, belt(XE)+1.2), (XE, line(XE, 3)), (150, line(150, 3)), (182, line(182, 3)), (208, line(208, 4.2)), (203, belt(203)+1.6)], GLASS)]
    art += [ln("side", (172, belt(172)), (171, 47), (160, 34), (156, 18), w=.35, c=LINE), ln("side", (174, belt(174)+1.2), (178, line(178, 3)), w=.9, c=DARK), fl("side", R(136, 47.5, 144, 48.7), LINE), ln("side", (14, 39), (60, 47), (222, 49.5), w=.2, c=LINE), ln("side", (XE+4, 18), (XE+4, belt(XE)), w=.35, c=LINE), ln("side", (XE+4, belt(XE)), (XE+4, line(XE, 3)), w=1.2, c=DARK)]
    for g, L, w in RL:
        lo = [(14, top(14)), (60, 51), (XD, belt(XD)), (XD, ZF+.5), (XE, ZF+.5), (XE, belt(XE)), (222, 54), (222, Z0)]+arcs[::-1]+[(14, Z0)]
        up = [(60, 51), (113, 80.5), (150, 80), (XT, ZT), (222, top(222)), (222, 54), (XE, belt(XE)), (XE, line(XE, ro)), (113, line(113, ro)), (XD, line(XD, ro)), (XD, belt(XD))]
        P = [V(x, g*YS, z) for x, z in lo]; Q = [V(x, g*yw(x, z), z) for x, z in up]; pc = Piece("", "x"); b0, b1, b2, b3 = P[1], P[2], P[5], P[6]
        f = pc.add(P if normal(P)[1]*g > 0 else P[::-1]); e = pc.hinge(f, Q, (0, g, .4), b2, b3); pc.crease(f, e, f.flat(b0), f.flat(b1))
        for i in (0, *range(6, len(P)-1)):
            if i in (7, 15, 23): continue                 # no flaps on the lower edges
            pc.edge_tab(f, P[i], P[i+1], h=4.5)
        pc.edge_tab(f, P[-1], P[0], h=4.5)
        for i in range(5): pc.edge_tab(e, Q[i], Q[i+1], h=4)
        s.reg("S"+L, f"Side, {w}", pc, BLUE, "body", art)
    # top: front frame, windscreen, roof and the frame of the tailgate in one sheet
    hw = {0: 28, 9: 42.6, 60: YS, 113: yw(113, 80.5), 150: yw(150, 80), XT: yw(XT, ZT), 235: 38}; pc = Piece("", "x"); pt = lambda x, y: V(x, y, top(x)); y9 = 39+8*4/9
    out = [[(0, 28), (5, 39), (9, y9)], [(9, y9), (14, YS), (60, YS)], [(60, YS), (113, hw[113])], [(113, hw[113]), (150, hw[150])], [(150, hw[150]), (XT, hw[XT])], [(XT, hw[XT]), (222, yw(222, top(222))), (235, 38)]]
    prev = None; cut = {1: (60, 16, YC), 5: (XT, 235, 32)}      # openings: the edge on the fold, the other edge, half width
    for i, o in enumerate(out):
        a, b = o[0], o[-1]; P = [pt(*p) for p in o]; M = [pt(x, -y) for x, y in o[::-1]]
        if i == 1: x, e, w = cut[1]; P += [pt(x, w), pt(e, w), pt(e, -w), pt(x, -w)]
        if i == 5: x, e, w = cut[5]; P += [pt(e, w), pt(x, w), pt(x, -w), pt(e, -w)]
        P += M; P = P if normal(P)[2] > 0 else P[::-1]
        if prev is None: f = pc.add(P)
        else:                                             # joined over the whole width, or only at the two arms
            A, Z = pt(*a), pt(a[0], -a[1]); f = pc.add(P, A, Z, prev.flat(A), prev.flat(Z)); w = cut[1][2] if i == 2 else cut[5][2] if i == 5 else 0
            for g in ((1, -1) if w else (1,)): pc.crease(prev, f, prev.flat(pt(a[0], g*a[1])), prev.flat(pt(a[0], g*w) if w else Z))
        if i in (3, 4):                                   # one piece of glass: the fold is marked at its edges only
            L = [l for l in (pc.folds, pc.valleys) if l and l[-1] == (prev.flat(A), prev.flat(Z))][0]; l = L.pop(); u = unit(V(*l[1])-V(*l[0]))*2.8; L += [(l[0], tuple(V(*l[0])+u)), (tuple(V(*l[1])-u), l[1])]
            for h in (prev, f): h.soft.append(l)
        prev = f
    for g in (1, -1): pc.edge_tab(prev, pt(222, g*yw(222, top(222))), pt(235, g*38), h=4)
    glass = lambda a, b, d: [(a, hw_(a)-d), (b, hw_(b)-d), (b, -hw_(b)+d), (a, -hw_(a)+d)]
    hw_ = lambda x: yw(x, top(x))
    s.reg("T", "Windscreen, roof and frames", pc, BLUE, "body", [fl("top", [(x, g*(hw_(x)-d)) for g, r in ((1, 1), (-1, -1)) for x, d in [(62, 3.4), (113, 3.4), (150, 3.4), (XT, hw_(XT)-30)][::r]], GLASS), fl("top", R(14.5, -39, 59.9, 39), DARK), fl("top", R(XT+.2, -33.4, 236, 33.4), DARK)] +[ln("top", (63.5, y), (69, y+27), w=.7, c=DARK) for y in (-32, 2)])
    # nose and back
    A = [(14, YS, top(14)), (5, 39, top(5)), (0, 28, 33), (0, -28, 33), (5, -39, top(5)), (14, -YS, top(14))]; q = [(14, YS), (6, 39), (2, 28), (2, -28), (6, -39), (14, -YS)]
    # the edge of the hood frame between x 5 and 14 bends at x 9: give the nose the same point
    A.insert(1, (9, y9, 38)); A.insert(-1, (9, -y9, 38)); q.insert(1, (9.6, y9)); q.insert(-1, (9.6, -y9))
    pc = strip("", A, [(x, y, Z0) for x, y in q], "x", (60, 0, 25), closed=False, front="T", h=4)
    for t in pc.tabs: t["text"] = ""
    s.reg("N", "Nose", pc, BLUE, "body", [fl("front", R(-60, 0, 60, 19), DARK), fl("front", [(-24, 20.5), (24, 20.5), (20, 23.5), (-20, 23.5)], DARK)]+mir("front", [(21, 28.8), (30, 31.5), (39, 33.6), (45.6, 37.2), (46.4, 34.5), (40, 30), (31, 28)], WHITE)+mir("front", [(33, 30), (39, 31.8), (42.5, 34), (42, 32.5), (39, 30.6), (34, 29.2)], TRIM)+mir("front", [(33, 20), (43, 20), (44, 24.5), (36, 23)], DARK))
    pc = Piece("", "x"); f = pc.add([V(235, y, z) for y, z in [(-38, Z0), (38, Z0), (38, 55), (32, 55), (32, 40), (-32, 40), (-32, 55), (-38, 55)]])
    for g in (1, -1):
        a, b, c, d, t = V(235, g*38, Z0), V(235, g*38, 55), V(222, g*YS, 54), V(222, g*YS, Z0), V(222, g*yw(222, top(222)), top(222))
        k = pc.hinge(f, [a, b, c, d], (1, g, 0), a, b); pc.hinge(k, [b, c, t], (1, g, .5), b, c)
    lamp = mir("back", [(26, 52.8), (44, 54), (47, 53), (47, 45), (44, 44.5), (42.5, 50), (26, 49)], RED2)
    s.reg("B", "Back", pc, BLUE, "body", [fl("back", R(-60, 0, 60, 24), DARK), fl("back", R(-33.5, 38, 33.5, 60), DARK)]+lamp+mir("back", R(28, 26, 38, 27.5), RED2)+[fl("back", [(-20, 17), (20, 17), (17, 21.5), (-17, 21.5)], GREY1)])
    # floor, front luggage tray, trunk
    pc = Piece("", "x"); f = pc.add([V(64.2, -46.6, ZF), V(168.4, -46.6, ZF), V(168.4, 46.6, ZF), V(64.2, 46.6, ZF)])
    for g in (1, -1):
        # the flap is narrower than the floor: it stops at the wheel arches
        a, b = V(64.2, g*46.6, ZF), V(168.4, g*46.6, ZF); pc.hinge(f, [a, b, V(166.8, g*46.6, Z0+.4), V(66.2, g*46.6, Z0+.4)], (0, g, 0), a, b)
    s.reg("C", "Cabin floor", pc, GREY1, "body", [fl("top", R(65, -46, 168, 46), GREY1)])
    zt = lambda x: top(x)-.3; x0, x1, z = 16, 59.9, ZF; pc = Piece("", "x"); y = YC-.1; C = [V(x0, -y, z), V(x1, -y, z), V(x1, y, z), V(x0, y, z)]; f = pc.add(C)
    for i in range(4):
        a, b = C[i], C[(i+1) % 4]; u, v = V(a[0], a[1], zt(a[0])), V(b[0], b[1], zt(b[0])); e = pc.hinge(f, [a, b, v, u], np.mean(C, axis=0)-(a+b)/2, a, b); pc.edge_tab(e, u, v, h=5 if i != 1 else 4.5)
        if i % 2 == 0: pc.edge_tab(e, a, u, h=4.5); pc.edge_tab(e, b, v, h=4.5)
    s.reg("Y", "Front luggage tray", pc, GREY1, "body")
    ZK = 39.5; pc = Piece("", "x"); K = [V(168.6, -46.6, ZK), V(222, -46.6, ZK), V(234.6, -37.8, ZK), V(234.6, 37.8, ZK), V(222, 46.6, ZK), V(168.6, 46.6, ZK)]; f = pc.add(K)
    for g, a, b in ((-1, K[0], K[1]), (1, K[5], K[4])): pc.hinge(f, [a, b, V(222, g*46.6, 53.6), V(168.6, g*46.6, belt(168.6)-.4)], (0, -g, 0), a, b)
    pc.edge_tab(f, K[5], K[0], h=6); pc.edge_tab(f, K[2], K[3], h=6); s.reg("K", "Trunk floor", pc, GREY1, "body", [ln("top", (x, -40), (x, 40), w=.5, c=TRIM) for x in (180, 226)])
    # wheel arches; each one has an inner wall, so that you can't look through the car
    for i, c in enumerate(AX):
        for g, L, w in RL:
            pc = Piece("", "x"); prev = None; a = arc(c); y = g*(YC+.4)
            for j, (p, q) in enumerate(zip(a, a[1:])):
                Q = [V(p[0], y, p[1]), V(p[0], g*46.6, p[1]), V(q[0], g*46.6, q[1]), V(q[0], y, q[1])]; o = V(c-(p[0]+q[0])/2, 0, WR-(p[1]+q[1])/2); prev = pc.hinge(prev, Q, o, Q[0], Q[1]) if prev is not None else pc.add(Q if np.dot(normal(Q), o) > 0 else Q[::-1])
                if j == 3: m = prev
            e = pc.hinge(m, [V(x, y, z) for x, z in a[1:7]], (0, g, 0), V(a[3][0], y, a[3][1]), V(a[4][0], y, a[4][1]))
            for j in (1, 2, 4, 5): pc.edge_tab(e, V(a[j][0], y, a[j][1]), V(a[j+1][0], y, a[j+1][1]), h=4)
            s.reg("AU"[i]+L, f"{('Front', 'Rear')[i]} wheel arch, {w}", pc, DARK, "body")
    # inside
    B("Q", "Rear seat", side([(138, 27.2), (136, 38), (158, 36.5), (164, 62), (168.4, 62), (168.4, 27.2)], -41.5, 41.5), SEAT, "body", [ln("front", (y, 28), (y, 62), w=.4, c=TRIM) for y in (-14, 14)]+[ln("top", (136, y), (160, y), w=.4, c=TRIM) for y in (-14, 14)])
    for g, L, w in RL: B("P"+L, f"Front seat, {w}", side([(92, 27.2), (90, 38), (93, 39.5), (110, 37.5), (117.5, 69), (122.5, 69), (118, 27.2)], *sorted((g*10, g*32))), SEAT, "body", [ln("front", (g*10, 59.5), (g*32, 59.5), w=.5, c=TRIM), ln("front", (g*14, 39), (g*14, 59), w=.3, c=TRIM), ln("front", (g*28, 39), (g*28, 59), w=.3, c=TRIM)])
    B("I", "Dashboard", side([(65, 27.2), (65, 48), (70, 49.5), (77.5, 45.5), (75, 36), (70, 27.2)], -44, 44), DARK, "body", [fl("back", R(-44, 41, 44, 44), "#B08D62")])
    B("J", "Centre console", (boxsec(79, 116, -4.8, 4.8, ZF+.2), boxsec(79, 116, -4.8, 4.8, 37)), DARK, "body", [fl("top", R(98, -3.6, 114, 3.6), GREY1)], h=4)
    s.plate("M", "Screen", [(83, y, z) for y, z in [(-3, 37.1), (3, 37.1), (3, 42), (9, 42), (9, 53), (-9, 53), (-9, 42), (-3, 42)]], (1, 0, 0), 4, DARK, "body", flap=0, art=[fl("back", R(-8, 43, 8, 52), "#7FB2D6"), ln("back", (-3, 43), (-3, 52))])
    B("H", "Steering column", side([(75+2.5*(z-36)/9.5, z) for z in (39.8, 44.4)]+[(84, 46), (85, 41.8)], -23.5, -18.5), DARK, "body", h=3.5)
    n = unit(V(4.2, 0, 1)); s.cap("V", "Steering wheel", V(84.5, -21, 43.9)+n*.1, n, 6.6, DARK, "body", art=[fl("back", disc(-21, 43.9, 4.8), TRIM), fl("back", R(-28, 42.6, -14, 45), DARK)])
    pr = [(46.5, ZF+.2), (46.5, belt(127.4)), (yw(127.4, top(127.4))-.5, top(127.4)-.4)]; inn = [(pr[2][0]-4.5, pr[2][1]-6), (40, belt(127.4)), (40, ZF+.2)]
    P = [V(127.4, y, z) for y, z in pr+[(-y, z) for y, z in pr[::-1]]+[(-y, z) for y, z in inn[::-1]]+inn]; pc = Piece("", "x"); f = pc.add(P if normal(P)[0] < 0 else P[::-1])
    for a, b, h in ((0, 1, 8), (1, 2, 8), (2, 3, 8), (3, 4, 8), (4, 5, 8), (5, 6, 5), (11, 0, 5)): pc.edge_tab(f, P[a], P[b], h=h)
    s.reg("R", "Door frame", pc, DARK, "body")
    # second layer inside the narrow pillars; it also covers the hinge flaps of the doors
    for g, L, w in RL:
        x0 = 69.6; lo = [(x0, ZF+1), (x0, belt(x0)), (XD, belt(XD)), (XD, ZF+1)]; up = [(x0, belt(x0)), (x0, top(x0)-1.2), (113, 79.1), (XE, top(XE)-1.2), (XE, top(XE)-ro), (113, 80.5-ro), (XD, top(XD)-ro), (XD, belt(XD))]
        P = [V(x, g*(YS-.4), z) for x, z in lo]; Q = [V(x, g*(yw(x, z)-.4), z) for x, z in up]; pc = Piece("", "x"); f = pc.add(P if normal(P)[1]*g < 0 else P[::-1]); pc.hinge(f, Q, (0, -g, -.4), P[1], P[2]); s.reg("E"+L, f"Pillar, {w}", pc, DARK, "body")
    # doors with mirrors, front and tailgate
    for g, L, w in RL:
        y = YS+.5; xr = XE+2.5; lo = [V(XD, g*y, 18.3), V(XD, g*y, belt(XD)), V(xr, g*y, belt(xr)), V(xr, g*y, 18.3)]; up = [V(x, g*(yw(x, z)+.5), z) for x, z in [(XD, belt(XD)), (XD, top(XD)-3), (113, top(113)-3), (xr, top(xr)-3), (xr, belt(xr))]]
        o, i = ("right", "left") if g > 0 else ("left", "right"); W = [(XD+1.2, belt(XD)+1.2), (XD+1.2, top(XD)-3), (113, top(113)-4.2), (xr-1.5, top(xr)-4.2), (xr-1.5, belt(xr)+1.2)]
        s.lid("D"+L, f"Door, {w}", lo, (0, g, 0), (lo[0], lo[3]), ((XD, g*y, 28.2), (XD, g*y, belt(XD)-.5), 0), BLUE, "door"+L, [fl("side", W, GLASS), fl(o, R(117, 47.2, 125, 48.4), LINE), ln(o, (XD, 47.8), (xr, 48.3), w=.2, c=LINE), fl(i, R(XD+2, 21, xr-2, 47), DARK), fl(i, R(XD+8, 34, xr-6, 38), "#B08D62"), fl(i, R(XD+6, 23, XD+30, 29), GREY1), fl(i, R(XD+10, 41, XD+17, 43), PALE)], up, (0, g, .4), (lo[1], lo[2]))
        B("Z"+L, f"Mirror, {w}", side([(78.5, 47.4), (80.5, 51), (87, 51), (87, 46.6)], *sorted((g*(y+.1), g*(y+8)))), BLUE2, "door"+L, [fl("back", R(-99, 0, 99, 99), PALE)], h=3.5)
    t = lambda x, y: V(x, y, top(x)+.45); L = [t(9.6, -36), t(14.5, -41), t(59.7, -43.6), t(59.7, 43.6), t(14.5, 41), t(9.6, 36)]
    s.lid("O", "Front lid", L, (0, 0, 1), (L[0], L[5]), (t(59.7, -29), t(59.7, 29), 0), BLUE, "front", [ln("top", (16, y), (59, y*1.12), w=.3, c=LINE) for y in (-30, 30)]+[fl("bot", R(16, -34, 54, 34), DARK)])
    y = 34.4; q = lambda y, z: V(235.5, y, z); lo = [q(-y, 36), q(y, 36), q(y, 55.3), q(-y, 55.3)]; up = [q(-y, 55.3), q(y, 55.3), t(XT+.2, y), t(XT+.2, -y)]; v = lambda x, d: (x, d)
    s.lid("G", "Tailgate", lo, (1, 0, 0), (lo[0], lo[1]), (t(XT+.2, -30), t(XT+.2, 30), 1), BLUE, "gate", [fl("top", [(XT, -30), (XT, 30), (222, 30), (222, -30)], GLASS), ln("top", (228, -34.4), (228, 34.4), w=1.2, c=DARK), fl("bot", [(XT+2, -30), (XT+2, 30), (222, 30), (222, -30)], GLASS), fl("back", R(-13, 41, 13, 47.5), PALE), fl("front", R(-30, 39, 30, 52), DARK)]+mir("back", [(26, 52.8), (40, 53.7), (40, 49.8), (26, 49)], RED2), up, (.4, 0, 1), (lo[2], lo[3]))
    s.place(("Y", "F"), ("C", "F"), ("Q", "C"), ("PR", "C"), ("PL", "C"), ("I", "C"), ("J", "C"), ("H", "I"), ("ZR", "DR"), ("ZL", "DL")); return s
ORDER = "F Q W1Rf T C G DL O SL SR K W2L Y M W1Lf W2Lf I DR X1 X2 PR UL W2R B R N J W1Rt W2Rt W2Lt UR AL AR W1R W2Rf PL EL V ER ZR ZL W1Lt W1L H".split()

def words(s, extra=()):
    """extra: parts that are added in a last step of their own"""
    I = s.items; ev = [k for k in s.pieces if k not in extra]; wh = ["W1R", "W1L", "W2R", "W2L"]; wt = [k+"t" for k in wh]; wf = [k+"f" for k in wh]; g = lambda k: 1 if "R" in k else -1; car = ["F", "X1", "X2"]+wh+wt+wf
    cabin = ["C", "Q", "PR", "PL", "I", "J", "M", "H", "V"]; doors = ["DR", "DL", "ZR", "ZL", "ER", "EL"]; shell = ["SR", "SL", "T", "N", "B"]; allopen = dict(doorR=62, doorL=-62, front=50, gate=-70); low = lambda K, d: {k: (0, 0, d) for k in K}
    s.cover = [(I(ev, pose=allopen), (28, 32), (108, 84, 180, 112)), (I(ev), (145, 18), (176, 10, 108, 66))]
    s.intro = lambda n, p, colour: [("Size", ["24 cm long, 10 cm wide and 8 cm tall.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["Both front doors, the front lid and the tailgate open and close. The four wheels turn."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages. Nothing else is needed to make it strong.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the axles on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut out all holes and openings while the part is still flat.", "Fold the hinges of the doors and lids a few times both ways before you glue them.", "A thin outline with a letter shows where that part is glued on.", "L and R are the driver's left and right."])]
    s.names = [("F X W", "chassis, axles, wheels (t: tyre, f: outer face)"), ("S E", "sides, pillars inside them"), ("T N B", "windscreen and roof, nose, back"), ("D Z", "doors, mirrors"), ("O G", "front lid, tailgate"), ("Y K", "front luggage tray, trunk floor"), ("C R", "cabin floor, door frame"), ("P Q", "front seats, rear seat"), ("I J M H V", "dashboard, console, screen, steering"), ("A U", "wheel arches, front and rear")]
    s.steps = [
    ("Chassis and axles", ["F", "X1", "X2"], I(["F", "X10", "X20"], move={"X10": (0, 66, 0), "X20": (0, 66, 0)}), (35, 18), "Glue the chassis F as a closed box. Snip between the small flaps of the axles X. Roll them round a pencil, the way the arrows point, with the printed side out. Glue the last turn. Push them through the chassis, without glue: they must turn."),
    ("Wheels", wh+wt+wf, I(wh+wt+wf+["X1", "X2"], ["F"], {**{k: (0, 6*g(k), 0) for k in wh}, **{k: (0, 16*g(k), 0) for k in wt}, **{k: (0, 34*g(k), 0) for k in wf}}), (35, 14), "Roll each tyre strip t round a thick pen, close it to a ring and fold the small flaps in. Glue the disc with the hole on one side, flat on the table. Put this cup on an axle, fold the flaps of the axle open inside it, like a flower, and glue them. Glue the outer face f on last. Leave about 1 mm between wheel and chassis."),
    ("Cabin", cabin, I(cabin, move={"PR": (0, 0, 26), "PL": (0, 0, 26), "V": (12, 0, 5)}), (125, 34), "Fold the long sides of the floor C down. Glue the seats, the dashboard I and the console J as closed boxes, and glue them on the outlines. Fold the screen M double and stand it on the front end of the console, against the dashboard. Glue the steering wheel V on its column H, and H on the dashboard, on the left."),
    ("Doors and sides", ["SR", "SL"]+doors, I(["SR", "DR", "ZR", "ER"], move={"DR": (0, 16, 0), "ZR": (0, 28, 0), "ER": (0, -24, 0)}, pose=dict(doorR=35)), (50, 18), "Fold the doors D double and glue them. While the glue is wet, bend both layers at the window line, like the side S. Push the hinge flap through the opening and glue it behind the front edge. Then glue the pillar E inside, over that flap: it makes the frame stiff. Add the mirrors Z."),
    ("Roof, nose and back", ["T", "N", "B"], I(["T", "N", "B"], ["SR", "SL"]+doors, {"T": (0, 0, 30), "N": (-22, 0, 0), "B": (22, 0, 0)}), (35, 22), "Glue the roof T on the top flaps of the sides, one straight piece at a time, from the windscreen back. The glass is one piece: the two folds are marked only at its edges, so lay a ruler from mark to mark. Then glue the nose N in front, under T, and the back B behind. The two arms at the back of T rest on the posts of B."),
    ("Tray, front lid and tailgate", ["Y", "O", "G"], I(["Y", "O", "G"], shell+doors, {"Y": (0, 0, -36)}, dict(front=50, gate=-70)), (35, 22), "Y is printed on the inside: fold it into a tray, with its top flaps outwards. Glue it from below under the opening in T. Fold O and G double and glue them. Bend G as you did with the doors. The flap of O goes inside, on the back wall of the tray. The flap of G goes under the edge of the roof."),
    ("Arches, trunk and door frame", ["AR", "AL", "K", "R"], I(["AR", "AL", "K", "R"], shell+["Y"], low(["AR", "AL", "K", "R"], -34)), (35, -24), "Look from below. Fold down the walls of the arches A and glue them. Glue A on the flaps of the sides, dark side to the wheels, with the walls on the tray Y. Glue the trunk floor K between the sides, just below the opening in the back. Glue the frame R behind the back edges of the doors, with its flaps to the rear."),
    ("Cabin and rear arches", ["UR", "UL"], I(cabin+["UR", "UL"], shell+["AR", "AL", "K", "Y"], low(cabin, -40) | low(["UR", "UL"], -34)), (35, -20), "Push the cabin up into the body from below. Glue the long sides of C inside the sides of the body, the feet of R on the floor, and the front flap of K on the back of the rear seat. Make the rear arches U like the front ones, and glue them on the flaps of the sides."),
    ("Put it on its wheels", [], I([k for k in ev if k not in car], car, low([k for k in ev if k not in car], 40)), (35, 14), "Test first: the wheels must stand in the middle of the arches. Put glue on the outlines on top of the chassis. Lower the body, and press inside the front tray and the cabin for a minute. Check that nothing touches the wheels."),
    ("Open and close", [], I(ev, pose=allopen), (-125, 26), "Open everything a few times. If a door doesn't stay closed, fold its hinge sharply once more. If it catches on the frame, trim a little off its edge. Ready for the family trip!"),
    ]

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
