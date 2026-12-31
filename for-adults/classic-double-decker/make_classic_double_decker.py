# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Classic red double-decker with a half-width cab, an open platform, stairs, cut-out windows and seats on both decks; about 1:40, of 160 g paper.
The upper deck and the roof lift off, and the wheels roll. Run: uv run make_classic_double_decker.py
Mm, x from the front to the back, y to the driver's right, z from the ground."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from monument import *

RED, DEEP, CREAM, GLASS, DARK, STEEL, PALE, YEL, SEAT, WOOD, WHITE, TAN = "#C8322B", "#9E2620", "#F2E6C9", "#A9C9D6", "#2B2F33", "#9AA3AA", "#D5DADD", "#F2C230", "#3F7466", "#B98B5A", "#FFFFFF", "#D9C39A"
D, H, WR, AX = 8.4, 9., 12.5, (-75, 53)                   # tubes, holes, wheels, axles
W, X0, X1, C = 30, -105, 105, 5                            # half width, front, back, corners
FL, PF, TOP, UF = 26.7, 14, 63.5, 63.9                     # floor, platform, top of the lower walls, floor of the upper deck
BH, DOOR = -72, 68                                         # wall behind the bonnet, front of the platform
U, UZ0, UZ1 = .6, 60, 106                                  # the upper walls hang over the lower ones
LW = [(-66, 40, -38, 56), (-33, 40, -5, 56), (0, 40, 28, 56), (33, 40, 61, 56)]
UW = [(-95+33*i, 81, -67+33*i, 97) for i in range(6)]      # windows of the lower and of the upper deck
STAIR = (69, 99.5, 6.5, 28.3)                              # opening in the upper floor

class Bus(Monument):
    def net(s, key, name, faces, colour, tabs=(), cuts=(), art=(), h=5.5):
        """folded skin. faces: (number of the face it hangs on, points, direction of the printed side); tabs: (face, p, q[, height]); cuts: (face, points)"""
        pc = Piece("", "x"); F = []; near = lambda a, b: np.linalg.norm(V(*a)-V(*b)) < 1e-6
        for on, P, hint in faces:
            if on is None: P = [V(*p) for p in P]; P = P if np.dot(normal(P), V(*hint)) > 0 else P[::-1]; F.append(pc.add(P)); continue
            e = [p for p in P if any(near(p, q) for q in F[on].p3)]; assert len(e) == 2, (key, "faces must share one edge", len(e), P); F.append(pc.hinge(F[on], P, hint, *e))
        for f, a, b, *k in tabs:
            g = F[f]; p, q = g.flat(V(*a)), g.flat(V(*b)); u = unit(V(*q)-V(*p)); m = (V(*p)+V(*q))/2+V(u[1], -u[0])*.3
            if Polygon(g.p2).contains(Point(*m)): p, q = q, p
            pc.tab(p, q, h=k[0] if k else h)
            if len(k) > 1: pc.valleys.append(pc.folds.pop()); pc.tabs[-1]["text"] = k[1]       # this flap folds towards you
        for f, P in cuts: pc.cuts.append([F[f].flat(V(*p)) for p in P])
        return s.reg(key, name, pc, colour, "body", art)
    def open_up(s):
        """pictures with real openings: faces are cut into triangles round the windows"""
        for key, pc in s.pieces.items():
            if not pc.cuts or key in s.show: continue
            holes = unary_union([Polygon(q) for q in pc.cuts]); q = Piece("", "x")
            for f in pc.faces:
                P = Polygon(f.p2)
                if P.intersection(holes).area < .5: q.faces.append(f); continue
                T = [t for t in constrained_delaunay_triangles(P.difference(holes)).geoms if t.area > .01]; edge = P.difference(holes).boundary.buffer(.02)
                for t in T:
                    c = list(t.exterior.coords)[:3]; c = c if t.exterior.is_ccw else c[::-1]; g = Face([f.O+f.U*x+f.V*y for x, y in c], c, "x"); g.fill = f.fill
                    g.soft = list(f.soft)+[(a, b) for a, b in zip(c, c[1:]+c[:1]) if not edge.contains(LineString([a, b]))]
                    for pts, fill, stroke, w, closed in f.art:
                        if fill and len(pts) > 3:
                            for r in getattr(Polygon(pts).buffer(0).intersection(t), "geoms", None) or [Polygon(pts).buffer(0).intersection(t)]:
                                if r.geom_type == "Polygon" and r.area > .01: g.art.append((list(r.exterior.coords), fill, None, 0, True))
                        elif not fill and len(pts) > 1:
                            for r in _parts_(LineString(pts).intersection(t)): g.art.append((list(r.coords), None, stroke, w, False))
                    q.faces.append(g)
            s.show[key] = q
def _parts_(g): return [r for r in getattr(g, "geoms", [g]) if r.geom_type == "LineString" and r.length > .05]
def win(y, w, g=0): return [(w[0], y, w[1]), (w[2], y, w[1]), (w[2], y, w[3]), (w[0], y, w[3])]
def arch(x, z0=10, r=14, cz=None, a0=0, a1=180, n=10):
    t = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; return [(x+r*math.cos(q), WR+r*math.sin(q)) for q in t]

def build():
    s = Bus(file="classic-double-decker", title="Classic Double-Decker", sub="Red bus with stairs and seats on both decks, for adults", accent="#A32720", packing=(2., 2.), order=ORDER)
    s.inspired = "Inspired by the red double-decker buses of London. Not made or approved by their owner."; s.names, s.joints, s.chains = [], {}, dict(body=[]); B, net = s.block, s.net
    # ---- chassis, axles, wheels
    B("F", "Chassis", tuple([(x, -20, 6), (x, 20, 6), (x, 20, 26.5), (x, -20, 26.5)] for x in (-88.8, 67.7)), DARK, "body", [], [((x, y, WR), H) for x in AX for y in (-20, 20)], h=6)
    for i, x in enumerate(AX, 1):
        s.tube(f"X{i}", f"Axle, {('front', 'back')[i-1]}", (x, -22.2, WR), (x, 22.2, WR), D, 80, "body")
        for g, L in ((1, "R"), (-1, "L")): s.round_wheel(f"W{i}{L}", f"Wheel, {('front', 'back')[i-1]} {('left', 'x', 'right')[g+1]}", (x, g*21.8, WR), g, 6.4, WR, DARK, "body", [fl("side", disc(x, WR, 8), RED), fl("side", disc(x, WR, 3, 20), PALE)]+[fl("side", disc(x+5.4*math.cos(t), WR+5.4*math.sin(t), .8, 10), DARK) for t in np.arange(8)*math.pi/4], n=18, short=f"{('front', 'back')[i-1]} {('left', 'x', 'right')[g+1]}")
    # ---- floor with a step down to the open platform
    a, b = (AX[0]+14.5, AX[1]-14.6), AX[1]+14.6
    main = [(BH, -29.7, FL), (a[0], -29.7, FL), (a[1], -29.7, FL), (DOOR, -29.7, FL), (DOOR, 29.7, FL), (a[1], 29.7, FL), (a[0], 29.7, FL), (BH, 29.7, FL)]
    q = [(DOOR, -29.7), (100, -29.7), (X1-.3, -25), (X1-.3, -2), (X1-.3, 25), (100, 29.7), (DOOR, 29.7)]
    net("D", "Floor and platform", [(None, main, (0, 0, 1)), (0, [(DOOR, -29.7, FL), (DOOR, 29.7, FL), (DOOR, 29.7, PF), (DOOR, -29.7, PF)], (1, 0, 0)), (1, [(x, y, PF) for x, y in q], (0, 0, 1)),
        (2, [(DOOR, -29.7, PF), (100, -29.7, PF), (100, -29.7, 10), (DOOR, -29.7, 10)], (0, -1, 0)), (2, [(X1-.3, -25, PF), (X1-.3, -2, PF), (X1-.3, -2, 10), (X1-.3, -25, 10)], (1, 0, 0))], TAN,
        [(0, (a[0], g*29.7, FL), (a[1], g*29.7, FL)) for g in (-1, 1)]+[(0, (BH, -29.7, FL), (BH, 29.7, FL), 5, 'up'), (2, (X1-.3, -2, PF), (X1-.3, 25, PF), 3.6), (2, (DOOR, 29.7, PF), (100, 29.7, PF), 3.6)],
        art=[ln("top", (x, -29), (x, 29), w=.2, c=WOOD) for x in np.arange(BH+6, X1, 6)]+[fl("back", R(-30, 14.1, 30, 26), CREAM), fl("left", R(DOOR, 9, 101, 14), WHITE), fl("back", R(-26, 9, -1, 14), WHITE)])
    # ---- lower walls: red outside, cream lining inside
    band = lambda v: [fl(v, R(-110, 58, 110, 60), CREAM)]
    lo = lambda g, x1: [(BH, g*W, TOP), (BH, g*W, 26.8)]+[(x, g*W, z) for x, z in arch(AX[0], a0=max(0, 70), a1=0)]+[(AX[0]+14, g*W, 10)]+[(AX[1]-14, g*W, 10)]+[(x, g*W, z) for x, z in arch(AX[1], a0=180, a1=0)]+[(AX[1]+14, g*W, 10), (x1, g*W, 10), (x1, g*W, TOP)]
    def dd(P): return [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i-1]) > .05]
    lower = band("side")+[ln("side", (BH, 34), (110, 34), w=.3, c=DEEP), ln("side", (BH, 24), (110, 24), w=.3, c=DEEP)]+[a for v in ("left", "right") for a in write(v, "CITY LINE", -8, 27, 4.6, YEL, .7)]
    rl = dd(lo(1, 100)); rl[1] = (BH, W, 26.8)
    net("SR", "Lower wall, right and back", [(None, rl, (0, 1, 0)), (0, [(100, W, 10), (X1, 25, 10), (X1, 25, TOP), (100, W, TOP)], (1, 1, 0)), (1, [(X1, 25, 10), (X1, -2, 10), (X1, -2, TOP), (X1, 25, TOP)], (1, 0, 0))], RED,
        [(0, (BH, W, TOP), (BH, W, 26.8))], [(0, win(W, w)) for w in LW]+[(2, [(X1, y, z) for y, z in R(4, 40, 20, 56)])], lower+[fl("back", R(-30, 58, 30, 60), CREAM), ("back", dict(pts=R(3, 18, 19, 23), fill=WHITE))]+write("back", "LN 195", 11, 19.2, 2.6, DARK, .5)+[fl("back", disc(22, 32, 1.8, 20), YEL), ("right", dict(pts=R(72, 40, 96, 56), fill=DEEP))])
    ll = dd(lo(-1, DOOR)); ll[-2:] = [(DOOR, -W, 10), (DOOR, -W, TOP)]
    net("SL", "Lower wall, left and front", [(None, ll, (0, -1, 0)), (0, [(BH, -W, TOP), (BH, -W, 26.8), (BH, W, 26.8), (BH, W, TOP)], (-1, 0, 0))], RED, [], [(0, win(-W, w)) for w in LW]+[(1, [(BH, y, z) for y, z in R(-25, 51, -4, 60)])], lower)
    seatless = lambda g, x0, x1, z0, z1, w: ([(x0, g*(W-.3), z0), (x1, g*(W-.3), z0), (x1, g*(W-.3), z1), (x0, g*(W-.3), z1)], [(0, win(g*(W-.3), t)) for t in w])
    for g, k, n in ((1, "LR", "right"), (-1, "LL", "left")):
        P, c = seatless(g, BH+.5, DOOR-.3, FL+.4, TOP, LW); net(k, f"Lining, lower {n}", [(None, P, (0, -g, 0))], CREAM, (), c)
    # ---- bonnet, cab and mudguard
    low = [(-89.2, 26.7), (-89.2, 10), (X0, 10)]
    B("N", "Bonnet", side([(BH-.2, 26.7)]+low+[(X0, 44), (-101, 48), (BH-.2, 48)], -20, .8), RED, "body", [("front", dict(pts=R(-17, 14, -2, 43), fill=STEEL)), ("front", dict(pts=R(-17, 40, -2, 43), fill=PALE))]+[ln("front", (y, 15), (y, 39.5), w=.45, c=DARK) for y in np.arange(-15.5, -3, 1.7)]+[ln("left", (x, 31), (x, 41), w=.5, c=DEEP) for x in np.arange(-94, -78, 3)]+[ln("top", (X0, -9.5), (BH, -9.5), w=.3, c=DEEP)])
    B("K", "Driver's cab", side([(BH-.2, 26.7)]+low+[(X0, 44), (-99.4, TOP), (BH-.2, TOP)], 1.2, W), RED, "body", [("front", dict(pts=R(4, 45.5, 27.5, 60), fill=GLASS)), ("side", dict(pts=[(-101.6, 44), (-98, 60), (-88, 60), (-88, 44)], fill=GLASS)), ("side", dict(pts=R(-85.5, 44, -76, 60), fill=GLASS)), ("side", dict(pts=R(-87, 29, -74.5, 61.5), w=.35)), fl("side", R(-85, 38, -81, 39.4), PALE), fl("front", disc(21, 20, 4), PALE), fl("front", disc(21, 20, 2.8), WHITE), ln("front", (1, 34), (30, 34), w=.3, c=DEEP)])
    B("G", "Mudguard", side([(BH-.2, 26.7)]+low+[(X0, 22), (-99, 30), (BH-.2, 30)], -W, -20.3), RED, "body", [fl("front", disc(-25, 18, 3.8), PALE), fl("front", disc(-25, 18, 2.6), WHITE)], h=4)
    # ---- stairs on the platform
    n = 7; dz, dx = (UF-PF)/n, 4.3; x, z = 99.2, PF+.2; F = []; T = []; y0, y1 = 8.2, 28
    for i in range(n):
        F.append((None if not F else len(F)-1, [(x, y0, z), (x, y1, z), (x, y1, z+dz), (x, y0, z+dz)], (1, 0, 0))); z += dz
        if i < n-1: F.append((len(F)-1, [(x, y0, z), (x, y1, z), (x-dx, y1, z), (x-dx, y0, z)], (0, 0, 1))); T.append((len(F)-1, (x, y0, z), (x-dx, y0, z), 3.4)); x -= dx
    net("Q", "Stairs", F, TAN, T+[(0, (99.2, y0, PF+.2), (99.2, y1, PF+.2), 4)])
    s.plate("Z", "Side of the stairs", [(99.6, 7.9, PF+.2), (99.6, 7.9, 28), (81, 7.9, 62.5), (69.5, 7.9, 62.5), (69.5, 7.9, 48), (91, 7.9, PF+.2)], (0, -1, 0), 2, CREAM, "body", 5, [("side", dict(pts=[(97.5, 27), (80, 59.5), (77.5, 59.5), (95, 27)], fill=WOOD))])
    # ---- seats: one long strip gives four rows
    def seats(key, name, x, y0, y1, z):
        F, T = [], []; add = lambda P, h: F.append((None if not F else len(F)-1, P, h)); bar = lambda xa, za, xb, zb: [(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)]
        for i in range(4):
            q = x+20*i; add(bar(q, z, q, z+7.5), (-1, 0, 0)); add(bar(q, z+7.5, q+9, z+7.5), (0, 0, 1)); add(bar(q+9, z+7.5, q+11, z+19), (-1, 0, .2)); add(bar(q+11, z+19, q+11.4, z), (1, 0, 0))
            if i < 3: add(bar(q+11.4, z, q+20, z), (0, 0, 1))
        k = len(F)-1; net(key, name, F, SEAT, [(0, (x, y0, z), (x, y1, z), 4), (k, (x+71.4, y0, z), (x+71.4, y1, z), 4)], art=[a for i in range(4) for a in [ln("top", (x+20*i+t, y0), (x+20*i+t, y1), w=.5, c=YEL) for t in (3, 6)]+[fl("top", R(x+20*i+11.5, -W, x+20*i+20, W), TAN)]]+[fl("front", R(-W, z+17, W, z+20), CREAM), fl("back", R(-W, z+17, W, z+20), CREAM)]+[ln("front", (y, z+7.5), (y, z+17), w=.5, c=YEL) for y in np.arange(y0+3, y1, 4.6)])
    seats("T1", "Seats, lower right", -65, 9, 28.8, FL+.2); seats("T2", "Seats, lower left", -65, -28.8, -9, FL+.2)
    for g, L, w in ((1, "R", "right"), (-1, "L", "left")):
        y = sorted((g*18.5, g*29)); B("J"+L, f"Bench over the wheel, {w}", (boxsec(23, 65, *y, FL+.2), boxsec(23, 65, *y, FL+8.5)), SEAT, "body", [ln("top", (x, -30), (x, 30), w=.5, c=YEL) for x in np.arange(26, 65, 5)])
    for i, (g, x) in enumerate(((1, -94), (1, -14), (-1, -94), (-1, -14)), 3): seats(f"T{i}", f"Seats, upper {'right' if g > 0 else 'left'}, {'front' if x < -50 else 'back'}", x, *sorted((g*8.6, g*28.8)), UF+.2)
    # ---- upper deck: floor with flaps up, two walls, linings, and the roof
    w, x1, k = W+U-.3, X1+U-.3, C; oc = [(x1-k, w), (x1, w-k), (x1, -w+k), (x1-k, -w), (-x1+k, -w), (-x1, -w+k), (-x1, w-k), (-x1+k, w)]; f = [(x, y, UF) for x, y in oc]; e = lambda *q: [(x, y, UF) for x, y in R(STAIR[0], STAIR[2], STAIR[1], STAIR[3])]
    net("E", "Upper floor", [(None, f, (0, 0, -1))], CREAM, [(0, f[i], f[i+1]) for i in (1, 3, 5)]+[(0, f[7], f[0])], [(0, e())], [ln("bot", (-90, y), (60, y), w=.25, c=WOOD) for y in (-6, 6)]+[fl("bot", disc(x, 0, 2.4, 20), YEL) for x in range(-55, 70, 30)], h=5)
    w, x1 = W+U, X1+U; O = [(x1-k, w), (x1, w-k), (x1, -w+k), (x1-k, -w), (-x1+k, -w), (-x1, -w+k), (-x1, w-k), (-x1+k, w)]
    wall = lambda p, q, z0=UZ0, z1=UZ1: [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]; hint = lambda p, q: (p[0]+q[0] if abs(p[0]+q[0]) > 30 else 0, p[1]+q[1], 0)
    deck = [fl(v, R(-110, 60, 110, 61.5), CREAM) for v in ("side", "front", "back")]+[fl(v, R(-110, 78, 110, 79), CREAM) for v in ("side",)]+[("side", dict(pts=R(-62, 63.6, 62, 76), fill=CREAM))]+[a for v in ("left", "right") for a in write(v, "TEA AT FOUR", 0, 66.4, 6.6, DEEP, 1.1)]
    cup = lambda c: [(c-5, 73.5), (c+5, 73.5), (c+3.5, 66), (c-3.5, 66)]
    deck += [a for c in (-51, 51) for a in (fl("side", disc(c+5.5, 70.5, 2.2, 20), DEEP), fl("side", disc(c+5.5, 70.5, 1.2, 16), CREAM), fl("side", cup(c), DEEP), fl("side", R(c-6, 64.8, c+6, 65.8), DEEP))]
    deck += [("front", dict(pts=R(-17, 63.5, 17, 77), fill=DARK)), ("back", dict(pts=R(-14, 64.5, 14, 76.5), fill=DARK))]+write("front", "7", 11.5, 66, 8.4, WHITE, 1.1)+write("front", "PARK", -4.5, 71.4, 3.8, YEL, .6)+write("front", "MUSEUM", -4.5, 65.6, 3.4, WHITE, .5)+write("back", "7 PARK", 0, 68.2, 4.7, WHITE, .8)
    uw = lambda y: [win(y, q) for q in UW]
    net("UR", "Upper wall, right and back", [(None, wall(O[7], O[0]), (0, 1, 0)), (0, wall(O[0], O[1]), (1, 1, 0)), (1, wall(O[1], O[2]), (1, 0, 0)), (2, wall(O[2], O[3]), (1, -1, 0))], RED, [(3, (*O[3], UZ0), (*O[3], UZ1))], [(0, q) for q in uw(w)]+[(2, [(x1, y, z) for y, z in R(-19, 81, 19, 97)])], deck)
    net("UL", "Upper wall, left and front", [(None, wall(O[3], O[4]), (0, -1, 0)), (0, wall(O[4], O[5]), (-1, -1, 0)), (1, wall(O[5], O[6]), (-1, 0, 0)), (2, wall(O[6], O[7]), (-1, 1, 0))], RED, [(3, (*O[7], UZ0), (*O[7], UZ1))], [(0, q) for q in uw(-w)]+[(2, [(-x1, y, z) for y, z in R(*q)]) for q in ((-23, 81, -1.8, 97), (1.8, 81, 23, 97))], deck)
    for g, key, n in ((1, "VR", "right"), (-1, "VL", "left")):
        P, c = seatless(g, -99.5, 99.5, UF+5.6, UZ1, UW); d = g*U; net(key, f"Lining, upper {n}", [(None, [(x, y+d, z) for x, y, z in P], (0, -g, 0))], CREAM, (), [(i, [(x, y+d, z) for x, y, z in q]) for i, q in c])
    w, x1 = W+U+.6, X1+U+.6; ro = [(x1-k, w), (x1, w-k), (x1, -w+k), (x1-k, -w), (-x1+k, -w), (-x1, -w+k), (-x1, w-k), (-x1+k, w)]
    z0, z1 = 98, UZ1+.4; F = [(None, [(*p, z1) for p in ro], (0, 0, 1))]; T = []
    for i in range(8):
        p, q = ro[i], ro[(i+1) % 8]; F.append((0, [(*p, z1), (*q, z1), (*q, z0), (*p, z0)], hint(p, q)))
        if i % 2 == 0: T += [(i+1, (*p, z1), (*p, z0), 4.5), (i+1, (*q, z1), (*q, z0), 4.5)]      # the small corner faces carry the flaps
    net("R", "Roof", F, RED, T, art=[ln("top", (x, -40), (x, 40), w=.25, c=DEEP) for x in range(-80, 90, 32)])
    for ch, pa in (("N", "F"), ("K", "F"), ("G", "N")): s.place((ch, pa))
    pole = Piece("", "x"); o = lambda z: [(101+.9*math.cos(t), -26+.9*math.sin(t), z) for t in np.arange(6)*math.pi/3]; pole = strip("", o(PF), o(TOP), "x", (101, -26, 40))
    for f_ in pole.faces: f_.fill = YEL
    s.show["pole"] = pole; s.group["pole"] = "body"; assert not s.covered(), s.covered(); return s
ORDER = "W2Rf UR T6 W1Rf T5 UL E K SR SL VR N F W2Lf JL W2L W1R D T2 W1Lf W1Lt R LL X1 W1L T1 Q Z W2Lt T3 VL W2R JR T4 LR W1Rt W2Rt X2 G".split()

def words(s):
    s.paint(); s.paint = lambda: None; s.open_up(); I = s.items; ev = list(s.pieces); wh = [k for k in ev if k[0] == "W"]; cups = [k for k in wh if k[-1] in "RL"]; tyres = [k for k in wh if k[-1] == "t"]; faces = [k for k in wh if k[-1] == "f"]; sd = lambda k: 1 if "R" in k else -1
    run = ["F", "X1", "X2"]+wh; low = ["D", "SR", "SL", "LR", "LL"]; nose = ["N", "K", "G"]; st = ["Q", "Z", "pole"]; s1 = ["T1", "T2", "JR", "JL"]; up = ["E", "UR", "UL", "VR", "VL"]; s2 = ["T3", "T4", "T5", "T6"]; lower = run+low+nose+st+s1; mv = lambda ks, z: {k: (0, 0, z) for k in ks}; ev = lower+up+s2+["R"]
    s.cover = [(I(ev), (35, 14), (112, 100, 172, 84)), (I(ev, move={**mv(up+s2, 45), "R": (0, 0, 95)}), (215, 22), (172, 8, 112, 88))]
    s.intro = lambda n, p, colour: [("Size", ["21 cm long, 11 cm high and 6 cm wide, about 1:40.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["The wheels roll. The roof and the whole upper deck lift off, so that you can look inside."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages.", "1 toothpick, for the pole on the platform.", "Tools: scissors, a sharp craft knife, steel ruler, white glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all windows and holes while the part is still flat.", "R and L are the driver's right and left. This bus drives on the left: its door is on the left."])]
    s.names = [("F X W", "chassis, axles, wheels (t: tyre, f: outer face)"), ("D", "floor and platform"), ("SR SL", "lower walls"), ("LR LL VR VL", "linings: second layer inside the walls"), ("N K G", "bonnet, driver's cab, mudguard"), ("Q Z", "stairs and their side"), ("T J", "seats, benches"), ("E", "floor of the upper deck"), ("UR UL", "upper walls"), ("R", "roof")]
    s.steps = [
    ("Chassis and wheels", run, I(["F", "X1", "X2"]+wh, move={**{k: (0, 8*sd(k), 0) for k in cups}, **{k: (0, 15*sd(k), 0) for k in tyres}, **{k: (0, 28*sd(k), 0) for k in faces}}), (35, 16), "Glue the chassis F as a box. Roll the tubes X round a pencil and push them through the holes, without glue. Roll the tyre strips t to rings, fold their flaps in, and glue the discs with the hole on one side. Put these cups on the tubes, fold the flaps of the tubes open inside and glue them. Glue the outer faces f on last. The axles must turn."),
    ("Walls: glue the linings first", ["SR", "SL", "LR", "LL"], I(["SR", "SL", "LR", "LL"], move={"LR": (0, -22, 0), "LL": (0, 22, 0), "SR": (0, 12, 0), "SL": (0, -12, 0)}), (35, 30), "Cut out all the windows. Glue lining LR on the back of SR and LL on the back of SL, flat on the table, window on window. The second layer makes the narrow pillars strong. Then fold the walls."),
    ("Floor and lower walls", ["D"], I(["D", "SR", "SL", "LR", "LL"], run, {"SR": (0, 16, 0), "LR": (0, 16, 0), "SL": (0, -16, 0), "LL": (0, -16, 0)}), (215, 26), "Fold floor D: a step down to the platform, the flaps down, only the front flap up. Glue it on the chassis, with the step against its back end. The wheels must stay free. Glue the walls on the flaps of the floor, below the linings, and glue SR on the front wall of SL. The platform stays open at the left and half of the back."),
    ("Bonnet, cab and mudguard", nose, I(nose, run+low, {"N": (-14, 0, 0), "K": (-14, 9, 0), "G": (-14, -9, 0)}), (35, 18), "Glue N, K and G as closed boxes. Glue them on the front of the chassis and against the front wall: bonnet N on the left of the middle, the high cab K on the right, and mudguard G outside the bonnet. Test the front wheels: they must turn."),
    ("Seats downstairs", s1, I(s1, run+low+nose), (215, 42), "Fold a strip T like a zigzag: front, seat, back, down, floor. Glue each back double, and glue the strip on the floor. T1 goes on the right and T2 on the left, close to the front wall. The benches J go over the back wheels."),
    ("Stairs and pole", ["Q", "Z"], I(st, run+low+nose+s1), (215, 26), "Glue Z double. Fold the stairs Q and glue their small flaps, and the lowest step, against the back of Z. Glue both on the platform, at the right: the stairs climb towards the front. Cut a toothpick to 49 mm, colour it yellow and glue it upright near the open corner."),
    ("Upper deck", up, I(up, move={"UR": (0, 14, 0), "VR": (0, 5, 0), "UL": (0, -14, 0), "VL": (0, -5, 0)}), (35, 32), "Glue linings VR and VL on the back of the upper walls, window on window, level with the top edge. Cut the opening for the stairs in floor E. Fold its flaps up. Glue the walls round it: the flaps go below the linings, and the walls hang 4 mm below the floor. The printed side of E looks down."),
    ("Seats upstairs", s2, I(s2, up), (215, 46), "Make the four strips T3 to T6. T3 and T4 go on the right, T5 and T6 on the left, the first row close to the front window. Keep the opening for the stairs free. Do not glue the upper deck on the bus: its walls hang over the lower ones and hold it in place."),
    ("Roof", ["R"], I(["R"], lower+up+s2, mv(["R"], 34)), (35, 26), "Fold the roof down on all sides. Glue the small flaps of the four corners first, then the edge. It is a lid: put it on without glue. Lift the roof and the upper deck to look inside. All aboard!"),
    ]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
