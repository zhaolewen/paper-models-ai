# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Angular electric pickup, about 1:24, with front doors, front lid, load bed and tailgate that open and turning wheels, of 160 g paper. Run: uv run make_wedge_pickup.py
Mm, x from the front to the back, y to the driver's right, z from the ground."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *

STEEL, STEEL2, DARK, GLASS, LINE, WHITE, RED2, GREY1, SEAT, TRIM = "#C3C9CD", "#AEB6BB", "#2B2F33", "#3F4C57", "#7E878D", "#FFFFFF", "#C8322B", "#59626A", "#DCDDDB", "#8D959C"
D, H = 8.4, 9.                                            # pencil tubes, holes
AX, WR, WY, WW = (37, 188.5), 18.5, 27.6, 13              # axles; radius, inner side and width of the wheels
YC, YS, ZF, Z0, ZA, ZB = 26, 42, 27., 16, 40, 42          # half widths of chassis and body; floor, lower edge, top of the wheel arches, floor of the load bed
XH, XD, XE = 46.5, 66, 106                                # hinge of the front lid; front and back of the door opening
PEAK, XB, TAIL = (105, 75), 150, (237, 54)                # highest point, front of the load bed, end of the body
belt = lambda x: 44+10*x/237
top = lambda x: 44+31*x/105 if x < 105 else PEAK[1]-(PEAK[1]-TAIL[1])*(x-PEAK[0])/(TAIL[0]-PEAK[0])
yw = lambda x, z: YS-15*(z-belt(x))/(75-belt(105))        # the windows lie in one plane that leans inwards
hw = lambda x: yw(x, top(x))
rear = lambda z: 234+3*(z-ZF)/27                          # x of the back panel
arc = lambda c: [(c-24, Z0), (c-24, ZF), (c-14, ZA), (c+14, ZA), (c+24, ZF), (c+24, Z0)]
def octo(x, z, r, n=48): return [(x+r*math.cos(t), z+r*math.sin(t)) for t in (np.arange(n)+.5)*2*math.pi/n]

def build():
    s = Robot(file="wedge-pickup", title="Wedge Pickup", sub="1:24 electric pickup with doors and a load bed that open, for adults", inspired="Inspired by the Tesla Cybertruck. Not made or approved by Tesla.", accent="#3E4A54", packing=(1.7, 2.), order=ORDER)
    s.joints = dict(cover=("y", XB, top(XB)), gate=("y", rear(ZB), ZB), front=("y", XH-.2, top(XH)+.45), doorR=("z", XD, YS+.5), doorL=("z", XD, -YS-.5))
    s.chains = dict(body=[], cover=["cover"], gate=["gate"], front=["front"], doorR=["doorR"], doorL=["doorL"]); B = s.block; RL = ((1, "R", "right"), (-1, "L", "left"))
    out_ = lambda Q, o: Q if np.dot(normal(Q), o) > 0 else Q[::-1]
    # chassis and wheels
    B("F", "Chassis", tuple([(x, -YC, 10.5), (x, YC, 10.5), (x, YC, ZF-.1), (x, -YC, ZF-.1)] for x in (20, 204)), DARK, "body", [], [((x, y, WR), H) for x in AX for y in (-YC, YC)], h=5)
    for i, x in enumerate(AX, 1):
        n = ("front", "back")[i-1]; s.tube(f"X{i}", f"Axle, {n}", (x, -WY-.8, WR), (x, WY+.8, WR), D, 66, "body")
        rim = [fl("side", octo(x, WR, 12.6), GREY1), fl("side", octo(x, WR, 11.2), STEEL2)]
        for k in range(7):                                # seven dark openings
            t = 2*math.pi*k/7+.2; q = lambda r, a: (x+r*math.cos(t+a), WR+r*math.sin(t+a)); rim.append(fl("side", [q(4.4, -.3), q(10.2, -.3), q(10.2, .3), q(4.4, .3)], DARK))
        rim.append(fl("side", octo(x, WR, 2.6, 7), DARK))
        for g, L, w in RL: s.round_wheel(f"W{i}{L}", f"Wheel, {n} {w}", (x, g*WY, WR), g, WW, WR, DARK, "body", rim, short=f"{n} {w}")
    # sides: the lower part, and the frame of the windows on top
    ro = 5.5; ln2 = lambda x, d: top(x)-d; art = [fl("side", R(-9, 0, 250, 21.5), DARK), fl("side", R(-9, 0, 14, ZF), DARK), fl("side", R(212, 0, 250, ZF), DARK)]
    art += [fl("side", [(x-24, Z0), (x-24, ZF), (x-14, ZA), (x+14, ZA), (x+24, ZF), (x+24, Z0), (x+28, Z0), (x+28, ZF+1), (x+16, ZA+3.4), (x-16, ZA+3.4), (x-28, ZF+1), (x-28, Z0)], DARK) for x in AX]
    art += [fl("side", [(XE, belt(XE)+1.5), (XE, ln2(XE, 3.4)), (148, ln2(148, 3.4)), (156, belt(156)+1.5)], GLASS), ln("side", (150, belt(150)+1.5), (146, ln2(146, 3.4)), w=.5, c=DARK), ln("side", (150, belt(150)), (150, 38), (158, 27), (158, 21.5), w=.35, c=LINE), fl("side", R(140, 45.6, 145, 46.6), DARK)]
    art += [ln("side", (XE+3.5, 21.5), (XE+3.5, belt(XE)), w=.35, c=LINE), ln("side", (XE+3.5, belt(XE)+1), (XE+3.5, ln2(XE+3.5, 3.4)), w=1.2, c=DARK)]
    for g, L, w in RL:
        lo = [(0, 44), (XD, belt(XD)), (XD, ZF+.5), (XE, ZF+.5), (XE, belt(XE)), TAIL, (234, ZF), (231, Z0)]+arc(AX[1])[::-1]+arc(AX[0])[::-1]+[(6, Z0), (3, ZF)]
        up = [(0, 44), PEAK, TAIL, (XE, belt(XE)), (XE, ln2(XE, ro)), (105, ln2(105, ro)), (XD, ln2(XD, ro)), (XD, belt(XD))]
        P = [V(x, g*YS, z) for x, z in lo]; Q = [V(x, g*yw(x, z), z) for x, z in up]; pc = Piece("", "x")
        f = pc.add(out_(P, V(0, g, 0))); e = pc.hinge(f, Q, (0, g, .4), P[4], P[5]); pc.crease(f, e, f.flat(P[0]), f.flat(P[1])); n = len(P)
        for i in range(5, n):
            if i not in (7, 13, 19): pc.edge_tab(f, P[i], P[(i+1) % n], h=4.5)       # no flaps on the lower edges
        for i in (0, 1): pc.edge_tab(e, Q[i], Q[i+1], h=4)
        s.reg("S"+L, f"Side, {w}", pc, STEEL, "body", art)
    # top: front frame, windscreen, roof and the frame of the load bed in one sheet
    pt = lambda x, y: V(x, y, top(x)); pc = Piece("", "x"); sym = lambda P: [pt(*p) for p in P]+[pt(x, -y) for x, y in P[::-1]]
    f = pc.add(out_(sym([(0, YS), (XH, hw(XH)), (XH, YC), (8, YC)]), V(0, 0, 1)))
    P = out_(sym([(XH, hw(XH)), (105, hw(105))]), V(0, 0, 1)); a, b = pt(XH, hw(XH)), pt(XH, -hw(XH)); m = pc.add(P, *((a, b) if np.allclose(P[(next(i for i, p in enumerate(P) if np.allclose(p, a))+1) % 4], b) else (b, a)), *((f.flat(a), f.flat(b)) if np.allclose(P[(next(i for i, p in enumerate(P) if np.allclose(p, a))+1) % 4], b) else (f.flat(b), f.flat(a))))
    for g in (1, -1): pc.crease(f, m, f.flat(pt(XH, g*hw(XH))), f.flat(pt(XH, g*YC)))
    u = pc.hinge(m, sym([(105, hw(105)), (237, YS), (237, 33), (XB, 26.5)]), (.2, 0, 1), pt(105, hw(105)), pt(105, -hw(105)))
    pc.edge_tab(f, pt(0, YS), pt(0, -YS), h=5)
    for g in (1, -1): pc.edge_tab(u, pt(237, g*YS), pt(237, g*33), h=4)
    s.reg("T", "Windscreen, roof and frames", pc, STEEL, "body", [fl("top", [(6, -36), (6, 36), (XH, 32), (XH, -32)], DARK), fl("top", [(50, hw(50)-2.5), (103, hw(103)-2), (103, -hw(103)+2), (50, -hw(50)+2.5)], GLASS), fl("top", [(107, hw(107)-2), (141, hw(141)-3), (141, -hw(141)+3), (107, -hw(107)+2)], GLASS), ln("top", (52, -30), (60, 22), w=.8, c=DARK)])
    # nose and back
    q = lambda x, z, y=YS: [V(x, -y, z), V(x, y, z)]
    pc = Piece("", "x"); a, b, c = q(0, 44), q(3, ZF), q(6, Z0); f = pc.add(out_([*a, *b[::-1]], V(-1, 0, 0))); pc.hinge(f, [*b, *c[::-1]], (-1, 0, 0), *b)
    s.reg("N", "Nose", pc, STEEL, "body", [fl("front", R(-39.5, 40.4, 39.5, 42.6), WHITE), fl("front", R(-50, 0, 50, ZF), DARK), fl("front", R(-14, 19, 14, 24.5), GREY1)]+mir("front", R(27, 30, 38, 34), WHITE)+mir("front", R(22, 20, 34, 23), GREY1))
    pc = Piece("", "x"); a, b = q(234, ZF), q(231, Z0); f = pc.add(out_([*a, V(237, YS, 54), V(237, 33.3, 54), V(rear(ZB), 33.3, ZB), V(rear(ZB), -33.3, ZB), V(237, -33.3, 54), V(237, -YS, 54)], V(1, 0, 0))); pc.hinge(f, [*a, *b[::-1]], (1, 0, 0), *a)
    s.reg("B", "Back", pc, STEEL, "body", mir("back", R(33.3, 48.5, 42, 51), RED2)+[fl("back", R(-50, 0, 50, ZF), DARK), fl("back", R(-15, 31, 15, 38), WHITE), fl("back", R(-13, 18.5, 13, 23.5), GREY1)]+mir("back", R(26, 20, 36, 23), RED2))
    # load bed: printed on the inside
    yb = lambda x: 26.5+6.5*(x-XB)/87; xe = rear(ZB)-.3; pc = Piece("", "x"); C = [V(XB, -26.5, ZB), V(xe, -yb(xe), ZB), V(xe, yb(xe), ZB), V(XB, 26.5, ZB)]; f = pc.add(C)
    up = lambda x, g: V(x, g*yb(x), top(x)-.3); e = pc.hinge(f, [C[0], C[3], up(XB, 1), up(XB, -1)], (1, 0, 0), C[0], C[3])
    pc.edge_tab(e, up(XB, 1), up(XB, -1), h=5); pc.edge_tab(f, C[1], C[2], h=5)
    for g, i, j in ((-1, 0, 1), (1, 3, 2)):
        k = pc.hinge(f, [C[i], C[j], up(xe, g), up(XB, g)], (0, -g, 0), C[i], C[j]); pc.edge_tab(k, up(XB, g), up(xe, g), h=4.5); pc.edge_tab(k, C[i], up(XB, g), h=4.5); pc.edge_tab(k, C[j], up(xe, g), h=4)
    s.reg("L", "Load bed", pc, DARK, "body", [ln("top", (XB+6, y), (xe-4, y), w=.6, c=GREY1) for y in range(-24, 25, 6)])
    # cabin floor, front luggage tray
    w = YS-.4; pc = Piece("", "x"); f = pc.add([V(61.4, -w, ZF), V(164.1, -w, ZF), V(164.1, w, ZF), V(61.4, w, ZF)])
    for g in (1, -1): a, b = V(61.4, g*w, ZF), V(164.1, g*w, ZF); pc.hinge(f, [a, b, V(163.4, g*w, Z0+.4), V(62.1, g*w, Z0+.4)], (0, g, 0), a, b)
    s.reg("C", "Cabin floor", pc, GREY1, "body")
    zt = lambda x: top(x)-.3; y = YC-.1; C = [V(8, -y, ZF), V(XH-.1, -y, ZF), V(XH-.1, y, ZF), V(8, y, ZF)]; pc = Piece("", "x"); f = pc.add(C)
    for i in range(4):
        a, b = C[i], C[(i+1) % 4]; k, v = V(a[0], a[1], zt(a[0])), V(b[0], b[1], zt(b[0])); e = pc.hinge(f, [a, b, v, k], np.mean(C, axis=0)-(a+b)/2, a, b); pc.edge_tab(e, k, v, h=4.5)
        if i % 2 == 0: pc.edge_tab(e, a, k, h=4.5); pc.edge_tab(e, b, v, h=4.5)
    s.reg("Y", "Front luggage tray", pc, GREY1, "body")
    # wheel arches
    def band(pc, prev, p, q, y0, y1, c):                  # one face of a wheel arch
        Q = [V(p[0], y0, p[1]), V(p[0], y1, p[1]), V(q[0], y1, q[1]), V(q[0], y0, q[1])]; o = V(c-(p[0]+q[0])/2, 0, WR-(p[1]+q[1])/2); Q = out_(Q, o)
        if prev is None: return pc.add(Q)
        i = next(i for i in range(4) if all(np.allclose(r[::2], p) for r in (Q[i], Q[(i+1) % 4]))); a, b = Q[i], Q[(i+1) % 4]; h = pc.add(Q, a, b, prev.flat(a), prev.flat(b)); pc.crease(prev, h, prev.flat(a), prev.flat(b)); return h
    for i, c in enumerate(AX):                            # each arch has an inner wall, so that you can't look through the car
        for g, L, n in RL:
            pc = Piece("", "x"); prev = None; a = arc(c); y = g*(YC+.4)
            for j, (p, r) in enumerate(zip(a, a[1:])):
                prev = band(pc, prev, p, r, y, g*w, c)
                if j == 2: m = prev
            e = pc.hinge(m, [V(x, y, z) for x, z in a[1:5]], (0, g, 0), V(a[2][0], y, ZA), V(a[3][0], y, ZA))
            for j in (1, 3): pc.edge_tab(e, V(a[j][0], y, a[j][1]), V(a[j+1][0], y, a[j+1][1]), h=4)
            s.reg("AU"[i]+L, f"{('Front', 'Rear')[i]} wheel arch, {n}", pc, DARK, "body")
    # inside
    B("Q", "Rear seat", side([(126, 27.2), (124.5, 36), (143, 35), (145.8, 60), (149.4, 60), (149.4, 27.2)], -33, 33), SEAT, "body", [ln("front", (y, 28), (y, 62), w=.4, c=TRIM) for y in (-11, 11)]+[ln("top", (124, y), (145, y), w=.4, c=TRIM) for y in (-11, 11)])
    for g, L, n in RL: B("P"+L, f"Front seat, {n}", side([(86, 27.2), (84.5, 36), (87, 37.3), (101, 35.6), (107, 61), (111.4, 61), (108, 27.2)], *sorted((g*7, g*26))), SEAT, "body", [ln("front", (g*7, 53), (g*26, 53), w=.5, c=TRIM)]+[ln("front", (g*y, 37), (g*y, 52.6), w=.3, c=TRIM) for y in (10.5, 22.5)])
    B("I", "Dashboard", side([(62.5, 27.2), (62.5, 44), (68, 46.5), (73.5, 42.5), (71.5, 34), (67, 27.2)], -36.5, 36.5), DARK, "body", [fl("back", R(-38, 38.6, 38, 40.6), WHITE)])
    B("J", "Centre console", (boxsec(75, 104, -4.2, 4.2, ZF+.2), boxsec(75, 104, -4.2, 4.2, 34.5)), DARK, "body", [fl("top", R(90, -3, 102, 3), GREY1)], h=4)
    s.plate("M", "Screen", [(78, y, z) for y, z in [(-3, 34.6), (3, 34.6), (3, 39), (8, 39), (8, 48.5), (-8, 48.5), (-8, 39), (-3, 39)]], (1, 0, 0), 4, DARK, "body", flap=0, art=[fl("back", R(-7, 40, 7, 47.5), "#7FB2D6"), ln("back", (-2.5, 40), (-2.5, 47.5))])
    B("H", "Steering column", side([(71.5+2*(z-34)/8.5, z) for z in (37, 41.2)]+[(79, 42.6), (80, 38.8)], -19, -14), DARK, "body", h=3.5)
    n = unit(V(3.8, 0, 1)); v = unit(V(-1, 0, 3.8)); pc = Piece("", "x"); pc.add(out_([V(79.5, -16.5, 40.7)+n*.1+V(0, 1, 0)*a+v*b for a, b in [(-6, -3), (-4.5, -4.2), (4.5, -4.2), (6, -3), (6, 3), (4.5, 4.2), (-4.5, 4.2), (-6, 3)]], n))
    s.reg("V", "Steering wheel", pc, DARK, "body", [fl("back", R(-20.5, 37.6, -12.5, 39.4), TRIM), fl("back", R(-20.5, 42, -12.5, 43.8), TRIM)])
    xr = XE+.4; pr = [(YS-.5, ZF+.2), (YS-.5, belt(xr)), (hw(xr)-.5, top(xr)-.4)]; inn = [(22, top(xr)-6), (35.5, belt(xr)), (35.5, ZF+.2)]
    P = [V(xr, y, z) for y, z in pr+[(-y, z) for y, z in pr[::-1]]+[(-y, z) for y, z in inn[::-1]]+inn]; pc = Piece("", "x"); f = pc.add(out_(P, V(-1, 0, 0)))
    for a, b, h in ((0, 1, 8), (1, 2, 8), (2, 3, 8), (3, 4, 8), (4, 5, 8), (5, 6, 5), (11, 0, 5)): pc.edge_tab(f, P[a], P[b], h=h)
    s.reg("R", "Door frame", pc, DARK, "body")
    # second layer inside the narrow pillars; it also covers the hinge flaps of the doors
    for g, L, n in RL:
        y = lambda x, z: g*(yw(x, z)-.4); lo = [(62, ZF+1), (62, belt(62)), (XD, belt(XD)), (XD, ZF+1)]; up = [(62, belt(62)), (62, top(62)-1.2), (105, 73.6), (XE, top(XE)-1.2), (XE, top(XE)-ro), (105, 75-ro), (XD, top(XD)-ro), (XD, belt(XD))]
        P = [V(x, g*(YS-.4), z) for x, z in lo]; Q = [V(x, y(x, z), z) for x, z in up]; pc = Piece("", "x"); f = pc.add(out_(P, V(0, -g, 0))); pc.hinge(f, Q, (0, -g, -.4), P[1], P[2]); s.reg("E"+L, f"Pillar, {n}", pc, DARK, "body")
    # doors with mirrors, front lid
    for g, L, n in RL:
        y = YS+.5; xr = XE+2.5; lo = [V(XD, g*y, 21.7), V(XD, g*y, belt(XD)), V(xr, g*y, belt(xr)), V(xr, g*y, 21.7)]; up = [V(x, g*(yw(x, z)+.5), z) for x, z in [(XD, belt(XD)), (XD, top(XD)-3), (105, 72), (xr, top(xr)-3), (xr, belt(xr))]]
        o, i = ("right", "left") if g > 0 else ("left", "right"); W = [(XD+1.2, belt(XD)+1.5), (XD+1.2, top(XD)-4), (105, 70.8), (xr-1.4, top(xr)-4.2), (xr-1.4, belt(xr)+1.5)]
        s.lid("D"+L, f"Door, {n}", lo, (0, g, 0), (lo[0], lo[3]), ((XD, g*y, 28.2), (XD, g*y, belt(XD)-.5), 0), STEEL, "door"+L, [fl("side", W, GLASS), fl(o, R(98, 45, 103, 46), DARK), fl(i, R(XD+2, 24, xr-2, 45.5), DARK), fl(i, R(XD+7, 34, xr-5, 37.5), GREY1), fl(i, R(XD+5, 26, XD+25, 30), GREY1), fl(i, R(XD+9, 40, XD+15, 42), WHITE)], up, (0, g, .4), (lo[1], lo[2]))
        B("Z"+L, f"Mirror, {n}", side([(68, 42.8), (69.8, 46.4), (75.5, 46.4), (75.5, 42.2)], *sorted((g*(y+.1), g*(y+7.5)))), DARK, "door"+L, [fl("back", R(-99, 0, 99, 99), STEEL)], h=3.5)
    n = unit(V(-31, 0, 105)); t = lambda x, y: pt(x, y)+n*.45; O = [t(1.4, -39.4), t(XH-.2, -hw(XH)+2), t(XH-.2, hw(XH)-2), t(1.4, 39.4)]
    s.lid("O", "Front lid", O, (0, 0, 1), (O[0], O[3]), (t(XH-.2, -25), t(XH-.2, 25), 0), STEEL, "front", [fl("bot", R(8, -30, 42, 30), DARK)])
    # cover of the load bed and tailgate
    n = unit(V(21, 0, 132)); o = lambda x, y: V(x, y, top(x))+n*.45
    s.plate("K", "Cover of the load bed", [o(XB+.4, -28.3), o(XB+.4, 28.3), o(236.6, 34.8), o(236.6, -34.8)], (0, 0, 1), 2, STEEL2, "cover", flap=0, art=[ln("top", (x, -40), (x, 40), w=.35, c=LINE) for x in range(156, 236, 6)]+[fl("bot", R(XB+4, -26, 233, 26), DARK)])
    k = lambda y, z: V(rear(z)+.3, y, z); s.plate("G", "Tailgate", [k(-32.6, ZB+.2), k(32.6, ZB+.2), k(32.6, 53.9), k(-32.6, 53.9)], (1, 0, 0), 2, STEEL, "gate", flap=0, art=[fl("back", R(-40, 48.5, 40, 51), RED2), fl("front", R(-30, 43.5, 30, 52.5), DARK)])
    s.place(("Y", "F"), ("C", "F"), ("Q", "C"), ("PR", "C"), ("PL", "C"), ("I", "C"), ("J", "C"), ("H", "I"), ("ZR", "DR"), ("ZL", "DL")); return s
ORDER = "J I W1R PL EL H C M W2Rt T DR W2L AR ZR W2Lf SR PR B Y F O W2R W2Rf R W2Lt W1Lf W1Rf K W1L L AL UL X2 W1Rt ER N ZL V SL Q DL G UR X1 W1Lt".split()

def words(s):
    I = s.items; ev = list(s.pieces); wh = ["W1R", "W1L", "W2R", "W2L"]; wt = [k+"t" for k in wh]; wf = [k+"f" for k in wh]; g = lambda k: 1 if "R" in k else -1; car = ["F", "X1", "X2"]+wh+wt+wf; low = lambda K, d: {k: (0, 0, d) for k in K}
    cabin = ["C", "Q", "PR", "PL", "I", "J", "M", "H", "V"]; doors = ["DR", "DL", "ZR", "ZL", "ER", "EL"]; shell = ["SR", "SL", "T", "N", "B"]; lids = ["O", "K", "G"]; allopen = dict(doorR=62, doorL=-62, front=48, cover=-40, gate=88)
    s.cover = [(I(ev, pose=allopen), (30, 30), (108, 84, 180, 112)), (I(ev), (145, 18), (176, 10, 108, 66))]
    s.intro = lambda n, p, colour: [("Size", ["24 cm long, 8 cm wide and 7.5 cm tall.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["Both front doors, the front lid, the cover of the load bed and the tailgate open and close. The four wheels turn."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages. Nothing else is needed to make it strong.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the axles on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut out all holes and openings while the part is still flat.", "Fold the hinges of the doors and lids a few times both ways before you glue them.", "A thin outline with a letter shows where that part is glued on.", "L and R are the driver's left and right. The plain L is the load bed."])]
    s.names = [("F X W", "chassis, axles, wheels (t: tyre, f: outer face)"), ("S E", "sides, pillars inside them"), ("T N B", "windscreen and roof, nose, back"), ("D Z", "doors, mirrors"), ("O Y", "front lid, front luggage tray"), ("L K G", "load bed, its cover, tailgate"), ("C R", "cabin floor, door frame"), ("P Q", "front seats, rear seat"), ("I J M H V", "dashboard, console, screen, steering"), ("A U", "wheel arches, front and rear")]
    s.steps = [
    ("Chassis and axles", ["F", "X1", "X2"], I(["F", "X10", "X20"], move={"X10": (0, 60, 0), "X20": (0, 60, 0)}), (35, 18), "Glue the chassis F as a closed box. Snip between the small flaps of the axles X. Roll them round a pencil, the way the arrows point, with the printed side out. Glue the last turn. Push them through the chassis, without glue: they must turn."),
    ("Wheels", wh+wt+wf, I(wh+wt+wf+["X1", "X2"], ["F"], {**{k: (0, 6*g(k), 0) for k in wh}, **{k: (0, 16*g(k), 0) for k in wt}, **{k: (0, 34*g(k), 0) for k in wf}}), (35, 14), "Roll each tyre strip t round a thick pen, close it to a ring and fold the small flaps in. Glue the disc with the hole on one side, flat on the table. Put this cup on an axle, fold the flaps of the axle open inside it, like a flower, and glue them. Glue the outer face f on last. Leave about 1 mm between wheel and chassis."),
    ("Cabin", cabin, I(cabin, move={"PR": (0, 0, 24), "PL": (0, 0, 24), "V": (12, 0, 4)}), (125, 34), "Fold the long sides of the floor C down. Glue the seats, the dashboard I and the console J as closed boxes, and glue them on the outlines. Fold the screen M double and stand it on the front end of the console. Glue the steering wheel V on its column H, and H on the dashboard, on the left."),
    ("Doors and sides", ["SR", "SL"]+doors, I(["SR", "DR", "ZR", "ER"], move={"DR": (0, 16, 0), "ZR": (0, 28, 0), "ER": (0, -22, 0)}, pose=dict(doorR=35)), (50, 18), "Fold the doors D double and glue them. While the glue is wet, bend both layers at the window line, like the side S. Push the hinge flap through the opening and glue it behind the front edge. Then glue the pillar E inside, over that flap: it makes the frame stiff. Add the mirrors Z."),
    ("Roof, nose and back", ["T", "N", "B"], I(["T", "N", "B"], ["SR", "SL"]+doors, {"T": (0, 0, 28), "N": (-20, 0, 0), "B": (20, 0, 0)}), (35, 22), "Glue the roof T on the top flaps of the sides. Start at the highest point. Glue the nose N in front, over the front flap of T, and the back B behind. The two arms of T rest on the posts of B. All the folds stay sharp."),
    ("Tray and load bed", ["Y", "L"], I(["Y", "L"], shell+doors, low(["Y", "L"], -40)), (35, 20), "Y and L are printed on the inside: fold them into trays and glue the corners. Fold the top flaps outwards. Glue them from below under T, exactly along the edges of the two openings. The back flap of L goes down, on the inside of B."),
    ("Lids and tailgate", lids, I(lids, shell+doors+["Y", "L"], pose=dict(front=48, cover=-40, gate=70)), (145, 26), "Fold O, K and G double and glue them. The flap of the front lid O goes inside, on the back wall of the tray. The flap of the cover K goes on the front wall of the load bed. The flap of the tailgate G goes on the floor of the load bed. The folds are the hinges."),
    ("Front arches and door frame", ["AR", "AL", "R"], I(["AR", "AL", "R"], shell+["Y", "L"], low(["AR", "AL", "R"], -32)), (35, -24), "Look from below. Fold the walls of the front arches A down and glue them, dark side to the wheels. Glue the arches on the flaps of the sides, with their walls on the tray Y. Glue the frame R behind the back edges of the doors, with its flaps to the rear."),
    ("Cabin and rear arches", ["UR", "UL"], I(cabin+["UR", "UL"], shell+["AR", "AL", "Y", "L"], low(cabin, -40) | low(["UR", "UL"], -34)), (35, -20), "Push the cabin up into the body from below. Glue the long sides of C inside the sides of the body, and the feet of R on the floor. Make the rear arches U like the front ones. Glue them on the flaps of the sides, from below, dark side to the wheels."),
    ("Put it on its wheels", [], I([k for k in ev if k not in car], car, low([k for k in ev if k not in car], 36)), (35, 14), "Test first: the wheels must stand in the middle of the arches. Put glue on the outlines on top of the chassis. Lower the body, and press inside the front tray and the cabin for a minute. Check that nothing touches the wheels, and open everything a few times. Ready to drive!"),
    ]

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
