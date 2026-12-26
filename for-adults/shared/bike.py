"""Construction shared by the bikes, 1:5, of printing paper only: a hollow frame of two side plates with bands between them,
hollow wheels glued on turning axle tubes, a fork that steers, cranks that turn and a work stand.
x to the back, y to the rider's right, z up from the road; the bottom bracket is at x = 0. Millimetres."""
import math
from shapely.geometry.polygon import orient
from robot import *
from shapely.geometry import Point
from shapely.ops import split, unary_union
boxsec = lambda x0, x1, y0, y1, z: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]

D, HOLE = 8.4, 9.                                   # tubes rolled round a pencil, and their holes
HW, ST = 7., 4.5                                    # half width of the frame, thickness of the stays and fork blades
RW, TW, BBZ = 68., 2.5, 54.                         # wheel radius, half width of the wheel, height of the bottom bracket
BLACK, DARK, GREY2, STEEL, WHITE = "#1F2226", "#2B2F33", "#6E767E", "#B9C0C6", "#FFFFFF"
P2 = lambda *a: np.array(a, float)

def line(p, q):                                     # line through two points as (point, direction)
    p, q = P2(*p), P2(*q); return p, (q-p)/np.linalg.norm(q-p)
def shift(l, d):                                    # parallel line, d to the left of its direction
    p, u = l; return p+P2(-u[1], u[0])*d, u
def meet(a, b):
    (p, u), (q, v) = a, b; t = np.linalg.solve(np.array([u, -v]).T, q-p); return tuple(p+u*t[0])

def simple(shape):
    """cut a shape with windows into pieces without windows"""
    out = []; todo = [shape]
    while todo:
        g = todo.pop()
        if g.geom_type != "Polygon": todo += [q for q in g.geoms if q.geom_type == "Polygon" and q.area > .01]; continue
        if not g.interiors: out.append(g); continue
        c = Polygon(g.interiors[0]).centroid; x0, y0, x1, y1 = g.bounds
        todo += list(split(g, LineString([(c.x+.0137, y0-1), (c.x+.0137, y1+1)])).geoms)
    return out

def windows(cx, n=8, r0=14, r1=51, w=2.2):
    """openings between n spokes"""
    out = []
    for i in range(n):
        a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; pt = lambda r, t: (cx+r*math.cos(t), RW+r*math.sin(t)); e0, e1 = math.asin(w/r0), math.asin(w/r1)
        out.append(Polygon([pt(r0, a+e0), *[pt(r1, a+e1+(b-a-2*e1)*k/4) for k in range(5)], pt(r0, b-e0)]))
    return out

class Bike(Robot):
    def sheet(s, pc, shape, at, hint):
        """flat part with windows; at: point of the drawing -> point in space"""
        o, u, v = at(0, 0), at(1, 0)-at(0, 0), at(0, 1)-at(0, 0); flip = np.dot(np.cross(u, v), V(*hint)) < 0; edges = []
        for g in simple(shape):
            r = list(g.exterior.coords)[:-1]; r = r if g.exterior.is_ccw != flip else r[::-1]
            f = Face([o+u*a+v*b for a, b in r], [(-a if flip else a, b) for a, b in r], "x"); pc.faces.append(f)
            for i in range(len(f.p2)):              # edges made by cutting are not drawn
                a, b = r[i-1], r[i]
                if shape.boundary.distance(Point((a[0]+b[0])/2, (a[1]+b[1])/2)) > .01: f.soft.append((f.p2[i-1], f.p2[i]))
        pc.cuts += [[(-a if flip else a, b) for a, b in h.coords[:-1]] for h in shape.interiors]
        return pc
    def band(s, key, name, pts, colour, group, solid, y=HW, h=4., art=(), holes=()):
        """strip between two side plates along the points (x, z); solid is the shape of the plates, the printed side looks away from it"""
        pc = Piece("", "x"); prev = None; q = lambda p, g: V(p[0], g*(y-.15), p[1])
        for a, b in zip(pts, pts[1:]):
            a, b = P2(*a), P2(*b); u = (b-a)/np.linalg.norm(b-a); n = P2(-u[1], u[0]); n = -n if solid.contains(Point((a+b)/2+n*.3)) else n
            F = [q(a, -1), q(b, -1), q(b, 1), q(a, 1)]; hint = V(n[0], 0, n[1])
            if prev is None: F = F if np.dot(normal(F), hint) > 0 else F[::-1]; prev = pc.add(F, F[0], F[1])
            else: prev = pc.hinge(prev, F, hint, q(a, -1), q(a, 1))
            for g in (-1, 1): pc.edge_tab(prev, q(a, g), q(b, g), h=h)
        pc.edge_tab(prev, q(pts[-1], -1), q(pts[-1], 1), h=5)
        for p, d in holes: s.hole(pc, key, p, d)
        return s.reg(key, name, pc, colour, group, art)
    def extrude(s, key, name, prof, y0, y1, colour, group, art=(), holes=(), h=3.6, at=None, parts=None, loose=None):
        """closed box with the side shape prof (x, z) between y0 and y1; the shape may have hollow corners.
        parts: long shapes get their band in two pieces, given as two lists of sides; the second piece is key+"2".
        loose: the faces are separate parts key+"a" (at y0) and key+"b" (at y1), and the band has one strip for each list of sides """
        at = at or (lambda x, y, z: V(x, y, z)); r = list(prof); n = len(r); ccw = Polygon(r).exterior.is_ccw; assert Polygon(r).is_valid
        A, B = [at(x, y0, z) for x, z in r], [at(x, y1, z) for x, z in r]; o = at(0, 0, 0); X, Y, Z = (at(*e)-o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
        big = sorted(range(n), key=lambda i: -math.dist(r[i], r[(i+1) % n]))
        def hint(j): d = P2(*r[(j+1) % n])-P2(*r[j]); return (X*d[1]-Z*d[0])*(1 if ccw else -1)
        def net(sides, ka, kb):
            pc = Piece("", "x"); prev = None; F = {}
            for j in sides:
                q = [A[j], A[(j+1) % n], B[(j+1) % n], B[j]]
                if prev is None: q = q if np.dot(normal(q), hint(j)) > 0 else q[::-1]; prev = pc.add(q, q[0], q[1])
                else: prev = pc.hinge(prev, q, hint(j), A[j], B[j])
                F[j] = prev
            for c, k, w in ((A, ka, -Y), (B, kb, Y)):
                if k is not None: pc.hinge(F[k], c, w, c[k], c[(k+1) % n])
                for j, f in F.items():
                    if j != k: pc.edge_tab(f, c[j], c[(j+1) % n], h=h)
            e = (sides[-1]+1) % n; pc.edge_tab(prev, A[e], B[e], h=5); return pc.finish()
        def pick(sides, kas, kbs):
            best = None
            for ka, kb in itertools.product(kas, kbs):
                try: pc = net(sides, ka, kb)
                except AssertionError: continue
                small = sum(max(0, .8*Polygon(pc.tabpoly(t, t["h"], t["ins"], t["slope"])).area-t["poly"].area) for t in pc.tabs); m = pc.shape.minimum_rotated_rectangle; e = m.exterior.coords; sc = m.area+12*small+1e6*(max(math.dist(e[0], e[1]), math.dist(e[1], e[2])) > 278)
                if best is None or sc < best[0]: best = (sc, pc)
            return best
        if loose:
            P = []
            for c, w, q in ((A, -Y, "a"), (B, Y, "b")): c = c if np.dot(normal(c), w) > 0 else c[::-1]; f = Piece("", "x"); f.add(c, c[0], c[1]); P.append((key+q, f"{name}, face {q}", f.finish()))
            for i, sides in enumerate(loose, 1): P.append((key+str(i), name+", band"+(f" {i}" if len(loose) > 1 else ""), net(sides, None, None)))
        else:
            best = None; todo = [([(k+i) % n for i in range(n)], big[:4]) for k in range(n)] if not parts else [(parts[0], [i for i in big if i in parts[0]][:4])]
            for sides, ks in todo:
                q = pick(sides, ks, ks)
                if q and (best is None or q[0] < best[0]): best = q
            assert best, (key, "no net found"); P = [(key, name+(", part 1" if parts else ""), best[1])]
            if parts: q = pick(parts[1], [None], [None]); assert q, (key, "no second net"); P.append((key+"2", name+", part 2", q[1]))
        for p, d in holes:
            hit = 0
            for k, _, q in P:
                try: s.hole(q, k, p, d); hit += 1
                except AssertionError: pass
            assert hit, (key, "no wall for the hole", p)
        s.solid[P[0][0]] = [f.p3 for _, _, q in P for f in q.faces]
        for k, nm, q in P: s.reg(k, nm, q, colour, group, art)
    def tf(s, key, pose, d=(0, 0, 0)):
        """turning round any line: kind "v" has a point and a direction"""
        J = [(s.joints[j], math.radians(pose.get(j, 0))) for j in s.chains[s.group[key]] if pose.get(j)]; d = V(*d)
        def f(p):
            for (o, u), t in J: q = p-o; p = o+q*math.cos(t)+np.cross(u, q)*math.sin(t)+u*np.dot(u, q)*(1-math.cos(t))
            return p+d
        return f
    # ---- parts ------------------------------------------------------------------
    def wheel(s, n, cx, group, windows, rim, art):
        """hollow wheel n round (cx, RW): two faces, two tyre strips, two collars that fix it on its axle"""
        nm = ("front", "rear")[n-1]; disc_ = Polygon(disc(cx, RW, RW, 72)); shape = disc_.difference(unary_union(windows)) if windows else disc_
        for g, L in ((-1, "L"), (1, "R")):
            pc = s.sheet(Piece("", "x"), shape, lambda x, z, g=g: V(x, g*TW, z), (0, g, 0)); s.reg(f"W{n}{L}", f"Wheel, {nm} {('right', 'left')[g < 0]}", pc, rim, group, art); c = V(cx, g*TW, RW)
            f = pc.faces[0]; pc.holes.append((*f.flat(c), HOLE))
            k = f"K{n}{L}"; s.collar(k, f"Collar, {nm} {('right', 'left')[g < 0]}", V(cx, g*(TW+.2), RW), V(0, g, 0), HW-TW-.7, group)
        for i, a in enumerate("ABC"):
            A = [(cx+(RW-.3)*math.cos(t), RW+(RW-.3)*math.sin(t)) for t in np.arange(13)*math.pi/18+i*math.pi*2/3]
            s.band(f"Y{n}{a}", f"Tyre, {nm} {i+1}", A, DARK, group, disc_, y=TW, h=3.2)
            pc = s.pieces[f"Y{n}{a}"]; keep = [(t["p"], t["q"]) for t in pc.tabs]; pc.folds = keep
            for f, q in zip(pc.faces, pc.faces[1:]):
                e = [p for p in f.p2 if min(math.dist(p, t) for t in q.p2) < .01]; f.soft.append(tuple(e)); q.soft.append(tuple(e))
        s.axle(f"X{n}", f"Axle, {nm}", V(cx, 0, RW), HW+ST, group, ("H%dL" % n, "H%dR" % n), 7.4)
    def collar(s, key, name, c, ax, w, group):
        """ring rolled round the tube; its flaps open on the wheel"""
        pc = Piece("", "x"); L, n = 82., 5; a = math.pi*(D+.8)/n; f = pc.add([V(0, 0, 0), V(L, 0, 0), V(L, w, 0), V(0, w, 0)])
        for i in range(n):
            x = L-(i+1)*a; pc.hinge(f, [(x, 0, 0), (x+a, 0, 0), (x+a-.7, -4.8, 0), (x+.7, -4.8, 0)], (0, 0, 1), (x, 0, 0), (x+a, 0, 0)); pc.valleys.append((f.flat(V(x, 0, 0)), f.flat(V(x+a, 0, 0))))
        s.reg(key, name, pc, WHITE, group); u = V(1, 0, 0); v = np.cross(ax, u); r = D/2+.7
        o = lambda p, q: [p+(u*math.cos(t)+v*math.sin(t))*q for t in np.arange(10)*math.pi/5]; q = strip("", o(c, r), o(c+ax*w, r), "x", c+ax*w/2); fl_ = Piece("", "x")
        for i in range(5):
            t0, t1 = 2*math.pi*i/5, 2*math.pi*(i+1)/5; P = lambda t, m: c+ax*.15+(u*math.cos(t)+v*math.sin(t))*(r+m); q.add([P(t0, 0), P(t1, 0), P(t1-.1, 4.8), P(t0+.1, 4.8)])
        for f in q.faces: f.fill = "#E9CD95"
        s.show[key] = q
    def axle(s, key, name, c, half, group, caps, r, h=3.):
        e = half+.5; s.tube(key, name, c-V(0, e, 0), c+V(0, e, 0), D, 76, group, h=h)
        for k, g in zip(caps, (-1, 1)):
            if k: s.cap(k, f"{name.replace('Axle', 'Cap')} {('right', 'left')[g < 0]}", c+V(0, g*(e+.3), 0), (0, g, 0), r, STEEL, group)
    def build(s):
        """everything that both bikes share; the numbers come from the script of the bike"""
        s.joints, s.chains = {}, dict(frame=[], stand=[], rear=["rear"], crank=["crank"], steer=["steer"], front=["front", "steer"])
        t = math.radians(s.head); d, b = V(math.cos(t), 0, math.sin(t)), V(math.sin(t), 0, -math.cos(t)); A = V(s.front, 0, RW); Q = A+b*s.rake
        s.loc = loc = lambda u, y, w: Q+b*u+d*w+V(0, y, 0); xz = lambda u, w: (lambda p: (p[0], p[2]))(loc(u, 0, w)); s.xz = xz; Y = V(0, 1, 0)
        s.joints = dict(steer=(Q, d), front=(A, Y), rear=(V(s.rear, 0, RW), Y), crank=(V(0, 0, BBZ), Y))
        # frame
        out, inn = s.shape(xz); s.out, s.inn = out, inn; shape = Polygon(out).difference(Polygon(inn)); s.outline = shape; assert shape.is_valid and shape.geom_type == "Polygon"
        for g, L in ((-1, "L"), (1, "R")):
            pc = s.sheet(Piece("", "x"), shape, lambda x, z, g=g: V(x, g*HW, z), (0, g, 0)); s.reg("F"+L, f"Frame, {('right', 'left')[g < 0]} side", pc, s.main_colour, "frame", s.paintwork)
            f = max(pc.faces, key=lambda f: Polygon(f.p2).contains(Point(f.flat(V(0, g*HW, BBZ))))); pc.holes.append((*f.flat(V(0, g*HW, BBZ)), HOLE))
        w0, w1 = s.headtube
        for i, idx in enumerate(s.bands, 1): s.band(f"B{i}", f"Frame band {i}", [out[j % len(out)] for j in idx], s.main_colour, "frame", shape, art=s.bandwork.get(i, ()), holes=[(loc(0, 0, w), HOLE) for w in (w0, w1)] if i == 1 else ())
        m = len(inn)-1; s.band("BV", "Frame band, window 1", inn[:m+1], s.second, "frame", shape); s.band("BW", "Frame band, window 2", [inn[m], inn[0]], s.second, "frame", shape)
        s.solid["FR"] = [f.p3 for k in ("FL", "FR", "BV", "BW", *[f"B{i}" for i in range(1, len(s.bands)+1)]) for f in s.pieces[k].faces]
        # stays, fork, steerer, wheels
        for g, L in ((-1, "L"), (1, "R")):
            y = sorted((g*HW, g*(HW+ST))); s.extrude("S"+L, f"Stays, {('right', 'left')[g < 0]}", s.stays, *y, s.second, "frame", s.staywork, [(V(x, q, z), HOLE) for x, z in ((0, BBZ), (s.rear, RW)) for q in y], loose=((1, 2, 3, 4, 5), (6, 7, 8), (9, 10, 11, 12, 0)))
        c = w0-.6; half = lambda w: 6.2+.6*w/c; e = HW+ST
        s.extrude("G", "Fork", [(-e, -7), (-HW, -7), (-HW, c-9), (HW, c-9), (HW, -7), (e, -7), (e, c), (-e, c)], -1, 1, s.second, "steer", s.forkwork, [(loc(-s.rake, q, 0), HOLE) for q in (-e, -HW, HW, e)]+[(loc(0, 0, w), HOLE) for w in (c, c-9)], at=lambda x, y, z: loc(-s.rake*(1-z/c)+y*half(z), x, z), parts=((5, 6, 7), (0, 1, 2, 3, 4)))
        s.stemtop = w1+.6+s.stemh; s.tube("X4", "Steerer", loc(0, 0, c-9.5), loc(0, 0, s.stemtop+.5), D, 76, "steer", h=2.6)
        s.cap("C1", "Cap under the fork crown", loc(0, 0, c-9.8), -d, 6.6, DARK, "steer"); s.cap("C2", "Cap on the stem", loc(0, 0, s.stemtop+.8), d, 7, DARK, "steer")
        s.wheel(1, s.front, "front", s.win1, s.rim, s.art1); s.wheel(2, s.rear, "rear", s.win2, s.rim, s.art2)
        # cranks: the chainring and a cap lock the tube, the arms are glued on them
        c = V(0, 0, BBZ); s.axle("X3", "Axle, cranks", c, HW+ST, "crank", ("H3L", None), 7.4); y = HW+ST+.8
        for i, k in enumerate(("R1", "R2")): s.cap(k, ("Chainring", "Chainring, second layer")[i], c+V(0, y+.25*(1-i), 0), (0, 1, 0), 20, BLACK, "crank", art=[("right", dict(pts=disc(0, BBZ, 18.3), fill=STEEL)), ("right", dict(pts=disc(0, BBZ, 13.5), fill=BLACK))])
        for g, L in ((-1, "L"), (1, "R")):
            y0 = y+.3 if g > 0 else y+.1; up = -g
            s.extrude("P"+L, f"Crank and pedal, {('right', 'left')[g < 0]}", [(-5, 0), (39, 0), (39, 17), (28, 17), (28, 3.6), (-5, 3.6)], -3.5, 3.5, DARK, "crank", (), at=lambda a, q, v, g=g, y0=y0, up=up: V(-up*a, g*(y0+v), BBZ-up*q))
        s.saddle(); s.cockpit(); s.stand(); return s
    def saddle(s):
        x, z = s.post; P = [(-24, -2.6), (-24, 2.6), (2, 5), (17, 14), (28, 13), (30, 7), (30, -7), (28, -13), (17, -14), (2, -5)]
        s.extrude("V", "Saddle", P, z+.2, z+6.2, BLACK, "frame", s.saddlework, at=lambda a, q, v: V(x+a, v, q))
    def stand(s):
        """work stand: the frame rests on it with its bottom bracket and its down tube; the wheels hang free"""
        a, b_, c = [P2(*s.out[i]) for i in (0, 1, 2)]; u = (c-b_)/np.linalg.norm(c-b_); q = b_+u*s.rest; gap = P2(0, -.2); a, b_, q = a+gap, b_+gap, q+gap; lo = -s.lift+6.2
        prof = [(a[0], lo), tuple(a), tuple(b_), tuple(q), (q[0], lo)]; s.extrude("T", "Stand, column", prof, -HW, HW, STEEL, "stand", h=4.5)
        n = P2(u[1], -u[0]); n = n if n[1] > 0 else -n; k = b_+u*7; e = [tuple(k+n*6), tuple(q+n*6), (q[0], k[1]-10), (k[0]+n[0]*6, k[1]-10)]
        for g, L in ((-1, "L"), (1, "R")): s.plate("E"+L, f"Stand, cheek {('right', 'left')[g < 0]}", [V(x, g*(HW+.3), z) for x, z in e], (0, g, 0), 0, STEEL, "stand")
        x0, x1 = s.basex; s.extrude("Z", "Stand, base", R(x0, -s.lift, x1, -s.lift+6), -38, 38, DARK, "stand", h=4.5)
        s.place(("T", "Z"))
    def grips(s, key, name, shapes, lever, X, Z, y0, y1):
        """the two hollow ends of the handlebar, their caps and their brake levers"""
        g = unary_union([Polygon(disc(0, 0, 6.6, 8)), *shapes]); P = [(X+x, Z+z) for x, z in list(orient(Polygon(g.exterior).simplify(.7)).exterior.coords)[:-1]]
        for q, L in ((-1, "L"), (1, "R")):
            w = ("right", "left")[q < 0]; y = sorted((q*y0, q*y1)); s.extrude(key+L, f"{name}, {w}", P, *y, BLACK, "steer", (), [(V(X, v, Z), HOLE) for v in y], loose=(tuple(range(len(P)//2)), tuple(range(len(P)//2, len(P)))))
            s.cap("C5"+L, f"Bar cap, {w}", V(X, q*(y1+.8), Z), (0, q, 0), 7.2, DARK, "steer")
            s.plate("U"+L, f"Brake lever, {w}", [V(X+x, q*(y1+.2), Z+z) for x, z in lever], (0, q, 0), 1, STEEL, "steer"); s.place(("U"+L, key+L+("a" if q < 0 else "b")))
    def guide(s, size, bar, barwords, more=()):
        """cover, introduction and building steps; more: extra steps after the handlebar"""
        I, P = s.items, list(s.pieces); by = lambda *a: [k for k in P if k.startswith(a)]; m = lambda K, d: {k: d for k in K}
        side_ = lambda K, d: {k: (0, d if "R" in k[1:] else -d, 0) for k in K}; bands = by("B"); stays = by("S"); grip = by("D", "C5", "U"); stand = by("T", "Z", "E"); frame = by("F")+bands
        W1, W2 = [k for k in by("W", "Y", "K") if k[1] == "1"], [k for k in by("W", "Y", "K") if k[1] == "2"]; H1, H2 = ["H1L", "H1R"], ["H2L", "H2R"]; crank = by("R", "P")+["X3", "H3L"]; fork = by("G"); top = ["N"]+[k for k in bar if k != "N"]+grip+[k for _, need, *_ in more for k in need]
        bike = [k for k in P if k not in stand]; pose = dict(steer=-28, crank=35)
        s.cover = [(I(P, pose=pose), (62, 10), (106, 68, 184, 128)), (I(P), (90, 1), (176, 8, 112, 60))]
        s.intro = lambda n, p, colour: [("Size", [size, f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["Both wheels turn, the fork steers and the cranks turn with their pedals."]),
            ("You need", ["Paper: A4 printing paper, 160 g, for all pages.", "Modelling clay: a flat lump inside the base of the stand.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the tubes on."]),
            ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all holes and windows while the part is still flat.", "L and R are the rider's left and right. A thin outline with a letter shows where that part is glued on."])]
        s.names = [("F B", "frame: sides, bands"), ("S", "stays: faces a and b, bands 1 to 3"), ("G N C1 C2", "fork (two parts), stem, their caps"), ("W Y K", "wheel faces, tyres, collars"), ("X", "tubes"), ("H", "caps of the axles"), ("R P", "chainring, cranks with pedals"), ("D U C5", "handlebar ends (faces a and b, bands 1 and 2), levers, caps"), ("V T E Z", "saddle, stand")]+s.morenames
        right = [k for k in W2 if k[-1] != "L"]
        s.steps = [
        ("Tubes", by("X"), I(["X10", "X40", "X30"], move={"X30": (-60, 0, 0), "X40": (0, 0, -40)}), (62, 14), "Snip between the small flaps. Roll each strip round a pencil, the way the arrows point, with the printed side out. Glue the last turn and take out the pencil. Keep the flaps straight until the tube is in its place."),
        ("Frame", bands+["FR"], I(["FR"]+bands, move={"FR": (0, 24, 0)}), (118, 14), "Fold the bands B and their flaps. Glue them edge to edge on the back of the right side FR: B1 under the down tube and round the head, B2 over the top, B3 behind the seat tube, BV and BW round the window. Glue the end flap of each band under the next one. Work slowly: this makes the frame straight."),
        ("Close the frame", ["FL", "V"], I(["FL", "V"], ["FR"]+bands, {"FL": (0, -26, 0), "V": (0, 0, 16)}), (62, 14), "Glue the left side FL on the bands, beginning at the head. Lay the frame on the table under a book while it dries, so that it doesn't twist. Glue the saddle V as a closed box and then on top of the seat post, with its nose to the front."),
        ("Stays", stays, I(stays, frame+["V"], side_(stays, 20)), (125, 16), "Glue the three bands of each side round the face a, edge to edge, and close it with the face b: a flat hollow V. Glue the V on the side of the frame: hole on hole at the bottom, and its upper end on the seat tube. Push a pencil through both holes at the back: it must stand square to the frame."),
        ("Wheels", W1+W2, I(right, move={"W2R": (0, 16, 0), "K2R": (0, 34, 0)}), (62, 12), "Glue the three strips Y to a ring and fold the flaps in. Glue the faces W on both sides, spokes behind spokes. Roll the collars K round one of the tubes and glue the last turn. They must still slide. Fold their flaps open and glue them on both sides of the wheels, exactly round the holes."),
        ("Fork", fork+["X4", "C1"], I(fork+["X4", "C1"], move={"C1": tuple(-14*x for x in s.joints["steer"][1]), "X4": tuple(12*x for x in s.joints["steer"][1])}), (62, 8), "Glue the two parts of the fork together. Push the steerer X4 through the crown from below, with a little glue in both holes. Fold its lower flaps open under the crown, glue them and glue the cap C1 over them. The tube must stand straight in line with the legs."),
        ("Handlebar", list(bar)+grip, I(["N"]+[k for k in bar if k != "N"]+grip, move=side_(grip, 14)), (62, 18), barwords), *more,
        ("Steering", ["C2"], I(fork+["X4", "C1", "C2"]+top, frame+stays+["V"], {**m(top, tuple(18*x for x in s.joints["steer"][1])), "C2": tuple(34*x for x in s.joints["steer"][1])}), (62, 10), "Push the steerer up through the head of the frame, without glue. Slide the stem on it. Leave half a millimetre of play, so that the fork turns easily. Fold the upper flaps open on the stem, glue them and glue the cap C2 on. Check that the handlebar is square to the fork."),
        ("Put the wheels in", H1+H2, I(W1+W2+["X1", "X2"]+H1+H2, frame+stays+fork+top, side_(H1+H2, 14)), (62, 8), "Slide an axle X halfway through one side, put the wheel between the legs and push the axle into the collars. Put glue on the middle of the axle and slide it into place, equally far out on both sides. Only the wheel is glued to it: the axle turns in the holes. Fold the flaps open and glue the caps H on them."),
        ("Cranks", crank[:-2]+["H3L"], I(crank, frame+stays, {**side_(["PR", "PL"], 26), "R1": (0, 12, 0), "R2": (0, 8, 0), "H3L": (0, -10, 0)}), (62, 12), "Push X3 through the bottom of the frame, without glue. Glue the chainring R1 on R2. On the right, fold the flaps open and glue R2 on them. On the left, glue on the cap H3L. Glue the cranks P as closed boxes and then on the chainring and the cap, one forward and one back."),
        ("Stand", stand, I(stand, move={"Z": (0, 0, -14), "EL": (0, -14, 0), "ER": (0, 14, 0)}), (62, 16), "Put a flat lump of clay in the base Z and close it. Glue the column T on the outline. Fold the cheeks E double and glue them on both sides of the column: their upper edges stick out and hold the down tube. Set the bike on it, without glue. Both wheels hang free. Turn them, the fork and the cranks!"),
        ]
        if more:                                          # one step too many for three pages: the tubes go to the cover page
            roll = s.steps.pop(0)[4]; old = s.intro; s.intro = lambda n, p, colour: old(n, p, colour)+[("First roll the tubes X", [roll])]
        assert len(s.steps) == 11, len(s.steps)
    morenames = []
