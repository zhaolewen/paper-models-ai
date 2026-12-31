"""Construction shared by the robots: closed boxes, folded brackets, double plates and rolled paper pegs.
Every joint is a rolled peg through holes, held by a round cap on each end. x to the back, y to the robot's right, z up.
Shapes are in mm in the standing pose; pictures turn them round the joints."""
import math, itertools
from papercraft import *
from shapely.geometry import Point
from shapely import constrained_delaunay_triangles
from reportlab.pdfgen import canvas

GREY = "#6E767E"
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
disc = lambda x, y, r, n=32: [(x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
fl = lambda v, p, c: (v, dict(pts=p, fill=c))
ln = lambda v, *p, w=.15, c=INK: (v, dict(pts=list(p), closed=False, w=w, stroke=c))
mir = lambda v, p, c: [fl(v, p, c), fl(v, [(-a, b) for a, b in p], c)]       # front and back views, left and right
def boxsec(x0, x1, y0, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
def side(prof, y0, y1): return [(x, y0, z) for x, z in prof], [(x, y1, z) for x, z in prof]
def frontal(prof, x0, x1): return [(x0, y, z) for y, z in prof], [(x1, y, z) for y, z in prof]

STROKES = dict(A="00 26 40|12 32", B="00 06 36 45 44 33 03|33 42 41 30 00", C="45 36 16 05 01 10 30 41", E="46 06 00 40|03 33", F="46 06 00|03 33", I="20 26", L="06 00 40", M="00 06 23 46 40", N="00 06 40 46", O="10 01 05 16 36 45 41 30 10", P="00 06 36 45 44 33 03", R="00 06 36 45 44 33 03|23 40", U="06 01 10 30 41 46", D="00 06 26 44 42 20 00", G="45 36 16 05 01 10 30 41 43 23", H="00 06|40 46|03 43", K="00 06|46 03 40", S="45 36 16 05 04 13 33 42 41 30 10 01", T="20 26|06 46", V="06 20 46", Y="06 23 46|23 20", X="00 46|06 40")
STROKES |= {"1": "14 26 20|10 30", "2": "05 16 36 45 44 00 40", "5": "46 06 03 33 42 41 30 10 01", "7": "06 46 10", "9": "43 33 13 04 05 16 36 45 43 30 10", " ": "00"}
def write(v, word, x, z, h, c, w=.9):
    """word in simple strokes, readable in the view v; x: its middle"""
    d = -1 if v in ("right", "front") else 1; k = h/6; L = (len(word)*5.6-1.6)*k
    return [ln(v, *[(x+d*(-L/2+(i*5.6+int(a))*k), z+int(b)*k) for a, b in q.split()], w=w, c=c) for i, ch in enumerate(word) if ch != " " for q in STROKES[ch].split("|")]
def lettering(word, x, z, h, c, w=.9):
    """word in simple strokes on both sides of a vehicle, readable from left and right"""
    k = h/6; L = (len(word)*5.6-1.6)*k; out = []
    for v, d in (("left", 1), ("right", -1)):
        for i, ch in enumerate(word):
            for q in STROKES[ch].split("|"): out.append(ln(v, *[(x+d*(-L/2+(i*5.6+int(a))*k), z+int(b)*k) for a, b in q.split()], w=w, c=c))
    return out

class Robot:
    def __init__(s, **k): s.__dict__.update(k); s.pieces, s.show, s.group, s.art, s.colour, s.dry, s.solid = {}, {}, {}, {}, {}, [], {}
    def reg(s, key, name, pc, colour, group, art=()):
        pc.name, pc.comp = name, "x"; pc.finish(); s.pieces[key] = pc; s.colour[key], s.group[key], s.art[key] = colour, group, list(art); return pc
    def block(s, key, name, AB, colour, group, art=(), holes=(), caps="AB", h=4.5, flaps=""):
        """closed box between two outlines (flaps: open end with glue flaps, for a face that is added later); tries all ways to join the end faces and keeps the neatest net"""
        A, B = [[V(*p) for p in q] for q in AB]; n = len(A); mid = np.mean(A+B, axis=0); best = None; d = np.mean(B, axis=0)-np.mean(A, axis=0)
        for r in range(n):
            a, b = A[r:]+A[:r], B[r:]+B[:r]
            for ka, kb in itertools.product(range(n), repeat=2) if n < 6 else [(i, i) for i in range(n)]:
                pc = strip("", a, b, "x", mid, front="f" if "A" in caps+flaps else "", rear="r" if "B" in caps+flaps else "", h=h)
                try:
                    for c, q, k, o in (("A", a, ka, -d), ("B", b, kb, d)):
                        if c not in caps: continue
                        P, Q = q[k], q[(k+1) % n]; f = next(f for f in pc.faces if any(np.allclose(P, t) for t in f.p3) and any(np.allclose(Q, t) for t in f.p3)); e = {tuple(np.round(f.flat(t), 3)) for t in (P, Q)}
                        same = lambda p, q: {tuple(np.round(p, 3)), tuple(np.round(q, 3))} == e
                        pc.tabs = [t for t in pc.tabs if not same(t["p"], t["q"])]; pc.folds = [t for t in pc.folds if not same(*t)]
                        pc.hinge(f, q, o, P, Q)
                    pc.finish()
                except AssertionError: continue
                small = sum(max(0, .8*Polygon(pc.tabpoly(t, t["h"], t["ins"], t["slope"])).area-t["poly"].area) for t in pc.tabs)
                sc = pc.shape.minimum_rotated_rectangle.area+12*small
                if best is None or sc < best[0]: best = (sc, pc)
        assert best, (key, "no net found"); pc = best[1]
        for t in pc.tabs: t["text"] = ""
        for p, dia in holes: s.hole(pc, key, p, dia)
        s.solid[key] = [f.p3 for f in pc.faces]; return s.reg(key, name, pc, colour, group, art)
    def hole(s, pc, key, p, dia):
        """round hole at 3D point p in every face that contains it"""
        p = V(*p); n = 0
        for f in pc.faces:
            if abs(np.dot(p-f.p3[0], f.n)) < .15 and Polygon(f.p2).buffer(-dia/2-1).contains(Polygon(disc(*f.flat(p), .01, 4))): pc.holes.append((*f.flat(p), dia)); n += 1
        assert n, (key, "no wall for the hole", p)
    def covered(s):
        """holes that end up behind a glue flap of the same part: (part, hole, mm of overlap)"""
        out = []
        for key, pc in s.pieces.items():
            for t in pc.tabs:
                f = next((f for f in pc.faces if any(min(math.dist(a, t["p"])+math.dist(b, t["q"]), math.dist(a, t["q"])+math.dist(b, t["p"])) < .01 for a, b in zip(f.p2, f.p2[1:]+f.p2[:1]))), None)
                if f is None: continue
                P, Q = (f.O+f.U*x+f.V*y for x, y in (t["p"], t["q"])); near = lambda g, X: any(np.linalg.norm(X-r) < .01 for r in g.p3)
                for g in pc.faces:
                    if g is f or not (near(g, P) and near(g, Q)): continue
                    p, q = V(*t["p"]), V(*t["q"]); u = unit(q-p); a, b = V(*g.flat(P)), V(*g.flat(Q)); w = unit(b-a); m = V(-w[1], w[0]); m = m if np.dot(np.mean(g.p2, axis=0)-a, m) > 0 else -m
                    lie = Polygon([a+w*np.dot(V(*r)-p, u)+m*abs(np.dot(V(*r)-p, V(-u[1], u[0]))) for r in t["poly"].exterior.coords])      # the flap, folded behind face g
                    out += [(key, (round(x, 1), round(y, 1), d), round(d/2-lie.distance(Point(x, y)), 1)) for x, y, d in pc.holes if Polygon(g.p2).contains(Point(x, y)) and lie.distance(Point(x, y)) < d/2]
        return out
    def swap_tab(s, key, P, Q):
        """move the glue flap on the edge P-Q to the other face that meets there"""
        pc = s.pieces[key]; P, Q = V(*P), V(*Q); has = lambda f: [any(np.linalg.norm(X-r) < .01 for r in f.p3) for X in (P, Q)] == [True, True]; F = [f for f in pc.faces if has(f)]; assert len(F) == 2, (key, "no such edge")
        same = lambda f, a, b: min(math.dist(f.flat(P), a)+math.dist(f.flat(Q), b), math.dist(f.flat(P), b)+math.dist(f.flat(Q), a)) < .01
        t, f = next((t, f) for t in pc.tabs for f in F if same(f, t["p"], t["q"])); pc.tabs.remove(t); pc.folds = [e for e in pc.folds if not same(f, *e)]
        pc.edge_tab(F[1-F.index(f)], P, Q, h=t["h"]); pc.finish()
    def wheel(s, key, name, c, g, w, r, hub, colour, group, art=(), n=12, hole=9., r0=None):
        """hollow wheel round c = inner side: a cup with a hole, and an outer face that is glued on last and locks the flaps of the axle. g: side (1 or -1)"""
        x, y, z = c; o = lambda q, Y: [(x+q*math.cos(t), Y, z+q*math.sin(t)) for t in (np.arange(n)+.5)*2*math.pi/n]
        s.block(key, name, (o(r0 or r, y), o(r, y+g*w)), colour, group, [], [((x, y, z), hole)], caps="A", flaps="B", h=4)
        P = [V(*p) for p in o(r-.3, y+g*(w+.2))]; P = P if np.dot(normal(P), V(0, g, 0)) > 0 else P[::-1]
        pc = Piece("", "x"); pc.add(P); s.reg(key+"f", name+", outer face", pc, colour, group, art)
    def round_wheel(s, key, name, c, g, w, r, colour, group, art=(), n=24, hole=9., short=None, r0=None, h=3.1, through=False):
        """round hollow wheel round c = inner side: key+"t" a tyre strip that is rolled, not folded; key the inside with the hole; key+"f" the outer face, glued on last. r0: other radius on the inside; through: a hole in the outer face, too"""
        x, y, z = c; r0 = r0 or r; o = lambda q, Y, m: [V(x+q*math.cos(t), Y, z+q*math.sin(t)) for t in np.arange(m)*2*math.pi/m]; a, b = y+g*.1, y+g*(w+.1)
        pc = strip("", o(r0-.3, a, n), o(r-.3, b, n), "x", V(x, (a+b)/2, z), rear="x", front="x", h=h); flaps = {(t["p"], t["q"]) for t in pc.tabs}
        for t in pc.tabs: t["text"] = ""
        pc.folds = [f for f in pc.folds if f in flaps]
        for f, h in zip(pc.faces, pc.faces[1:]):
            e = tuple(p for p in f.p2 if min(math.dist(p, q) for q in h.p2) < .01); f.soft.append(e); h.soft.append(e)
        s.reg(key+"t", "Tyre"+(f", {short or name}"), pc, colour, group)
        for k, Y, d, t, a_ in ((key, y, -g, name, ()), (key+"f", y+g*(w+.2), g, name+", outer face" if short is None else "Outer face", art)):
            P = o(r0 if k == key else r, Y, 48); P = P if np.dot(normal(P), V(0, d, 0)) > 0 else P[::-1]; pc = Piece("", "x"); f = pc.add(P)
            if k == key or through: pc.holes.append((*f.flat(V(x, Y, z)), hole))
            s.reg(k, t, pc, colour, group, a_)
    def plate(s, key, name, P, hint, k, colour, group, flap=None, art=(), holes=()):
        """flat part of two layers, folded over at edge k; flap: edge with a glue flap"""
        P = [V(*p) for p in P]
        if np.dot(normal(P), V(*hint)) < 0: P = P[::-1]; k = (len(P)-2-k) % len(P); flap = None if flap is None else (len(P)-2-flap) % len(P)
        pc = Piece("", "x"); f = pc.add(P, P[k], P[(k+1) % len(P)]); pc.hinge(f, P, -V(*hint), P[k], P[(k+1) % len(P)])
        if flap is not None: pc.edge_tab(f, P[flap], P[(flap+1) % len(P)], h=5)
        for p, d in holes: s.hole(pc, key, p, d)
        return s.reg(key, name, pc, colour, group, art)
    def lid(s, key, name, A, ha, fold, flap, colour, group, art=(), B=None, hb=None, bend=None):
        """door or lid of two layers, folded over at one edge; A: lower panel, B: upper panel beyond the bend; flap: part of the hinge edge that is glued inside the body, and 1 if it is on B"""
        pc = Piece("", "x"); A = [V(*p) for p in A]; A = A if np.dot(normal(A), V(*ha)) > 0 else A[::-1]; f = pc.add(A); i = pc.hinge(f, A, -V(*ha), *fold)
        if B: u = pc.hinge(f, B, hb, *bend); pc.hinge(i, B, -V(*hb), *bend)
        g = u if B and flap[2] else f; p, q = g.flat(V(*flap[0])), g.flat(V(*flap[1])); m = (np.array(p)+q)/2; d = unit(np.array(q)-p); o = m+V(d[1], -d[0])*.3
        if Polygon(g.p2).contains(Polygon([o, o+V(.01, 0), o+V(0, .01)])): p, q = q, p
        pc.tab(p, q, h=6.5); return s.reg(key, name, pc, colour, group, art)
    def bracket(s, key, name, x, y, z0, zp, dx, w, r, d, colour, group, side=1):
        """U-shaped fork standing on z0 with its pivot at x, zp; each ear is folded double"""
        u = 1 if zp > z0 else -1; pc = Piece("", "x"); x0, x1 = x-dx/2, x+dx/2; base = [V(*p) for p in boxsec(x0, x1, y-w/2, y+w/2, z0)]
        if normal(base)[2]*u < 0: base = base[::-1]
        f = pc.add(base, V(x0, y-w/2, z0), V(x1, y-w/2, z0)); t = zp+u*r; c = r*.55
        for g in (-1, 1):
            Y = y+g*w/2; E = [V(x0, Y, z0), V(x1, Y, z0), V(x1, Y, zp), V(x1-c, Y, t), V(x0+c, Y, t), V(x0, Y, zp)]
            e = pc.hinge(f, E, (0, -g, 0), E[0], E[1]); i = u*.6; E2 = [p+V(0, 0, i) if j < 2 else p for j, p in enumerate(E)]; pc.hinge(e, E2, (0, g, 0), E[3], E[4])
            s.hole(pc, key, (x, Y, zp), d)
        return s.reg(key, name, pc, colour, group)
    def peg(s, key, name, a, b, d, length, group, colour="#FFFFFF"):
        """rolled paper tube from a to b; the flat part is a plain strip"""
        a, b = V(*a), V(*b); L = float(np.linalg.norm(b-a)); ax = unit(b-a); u = unit(np.cross(ax, V(1, .3, .2))); v = np.cross(ax, u)
        pc = Piece("", "x"); pc.add([V(0, 0, 0), V(L, 0, 0), V(L, length, 0), V(0, length, 0)]); pc.marks.append((L/2+.8, length/2, "roll up this way  > > >", 6.5, 90, float(np.dot(rgb(colour), (.3, .59, .11)) < .5))); s.reg(key, f"{name}, {L:.0f} mm", pc, colour, group)
        o = lambda c: [c+(u*math.cos(t)+v*math.sin(t))*d/2 for t in np.arange(10)*math.pi/5]; q = strip("", o(a), o(b), "x", (a+b)/2)
        for f in q.faces: f.fill = "#D9B877" if colour == "#FFFFFF" else colour
        s.show[key] = q; return pc
    def tube(s, key, name, a, b, d, length, group, n=5, h=4.8, colour="#FFFFFF"):
        """rolled tube; its last turn has flaps on both ends that fold open like a flower. Pictures: key = open, key0 = straight, key1 = only the first end open"""
        s.peg(key, name, a, b, d, length, group, colour); pc = s.pieces[key]; f = pc.faces[0]; L = f.p3[1][0]; w = math.pi*d/n
        for x, o in ((0, 1), (L, -1)):
            for i in range(n):
                y = length-(i+1)*w; pc.hinge(f, [(x, y, 0), (x, y+w, 0), (x, y+w-.7, h), (x, y+.7, h)], (o, 0, 0), (x, y, 0), (x, y+w, 0))
        pc.finish(); a, b = V(*a), V(*b); ax = unit(b-a); u = unit(np.cross(ax, V(1, .3, .2))); v = np.cross(ax, u); wall = s.show[key]
        for k, ends in ((key, (1, 1)), (key+"0", (0, 0)), (key+"1", (1, 0))):
            q = Piece("", "x"); q.faces = list(wall.faces); s.show[k] = q; s.group[k] = group
            for c, e, opened in ((a, -ax, ends[0]), (b, ax, ends[1])):
                for i in range(n):
                    P = lambda t, m: c+(u*math.cos(t)+v*math.sin(t))*(d/2+(m if opened else 0))+e*(0 if opened else m); t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n
                    q.add([P(t0, 0), P(t1, 0), P(t1-.12, h), P(t0+.12, h)]).fill = "#E9CD95"
    def grip(s, key, *pts, d=6.6, r=4.6):
        """small holes with six snips round them: the little tongues press on the tube, so that the joint holds its pose"""
        pc = s.pieces[key]
        for p in pts:
            n = len(pc.holes); s.hole(pc, key, p, d)
            for x, y, _ in pc.holes[n:]: pc.lines += [((x+d/2*math.cos(t), y+d/2*math.sin(t)), (x+r*math.cos(t), y+r*math.sin(t))) for t in (math.pi*(i/3+1/6) for i in range(6))]
    def cap(s, key, name, c, axis, r, colour, group, hole=0, art=()):
        c, n = V(*c), V(*axis); u = unit(np.cross(n, V(.3, .2, 1) if abs(n[2]) < .5 else V(1, 0, 0))); v = np.cross(n, u); pc = Piece("", "x")
        f = pc.add([c+(u*math.cos(t)+v*math.sin(t))*r for t in np.arange(28)*math.pi/14])
        if hole: pc.holes.append((*f.flat(c), hole))
        return s.reg(key, name, pc, colour, group, art)
    def place(s, *pairs):
        """draw where each part is glued on, and check that the two parts really touch there"""
        for child, parent in pairs:
            tot = 0; dark = np.dot(rgb(s.colour[parent]), (.3, .59, .11)) < .5; holes = [Polygon(disc(*h)) for h in s.pieces[parent].holes]
            for f in s.pieces[parent].faces:
                for g in s.pieces[child].faces:
                    if abs(np.dot(f.n, g.n)) < .999 or (np.dot(f.n, g.n) > 0 and child in s.solid) or abs(np.dot(g.p3[0]-f.p3[0], f.n)) > .35: continue
                    q = Polygon([f.flat(p) for p in g.p3]).buffer(0); i = q.intersection(Polygon(f.p2))
                    if i.area < 8 or i.geom_type != "Polygon": continue
                    tot += i.area; b = q.exterior.intersection(Polygon(f.p2).buffer(-.05))
                    for e in _lines(b): f.post = getattr(f, "post", [])+[(list(e.coords), None, "#FFFFFF" if dark else "#000000", .16, False)]
                    j = i.buffer(-1.5).difference(unary_union([h.buffer(2.5) for h in holes])) if holes else i; i = i if j.is_empty else j; c = i.centroid if i.contains(i.centroid) else i.representative_point(); s.pieces[parent].marks.append((c.x, c.y-.8, child, 5.5, 0, float(dark)))
            assert tot > 15, (child, parent, "do not touch", tot)
    def paint(s):
        for key, pc in s.pieces.items():
            for f in pc.faces:
                f.fill = s.colour[key]
                for v, kw in s.art[key]: mark(f, v, **kw)
                for a in getattr(f, "post", []): f.art.append(a); f.layers[id(a)] = 999
    # ---- movement ---------------------------------------------------------------
    def tf(s, key, pose, d=(0, 0, 0)):
        J = [(s.joints[j], math.radians(pose.get(j, 0))) for j in s.chains[s.group[key]] if pose.get(j)]; d = V(*d)
        def f(p):
            for (kind, a, b), t in J:
                c, q = math.cos(t), math.sin(t)
                if kind == "x": p = p+V(-math.degrees(t), 0, 0); continue                      # slides forward, in mm
                if kind == "y": x, z = p[0]-a, p[2]-b; p = V(a+x*c+z*q, p[1], b+z*c-x*q)      # positive: the lower end swings forward
                else: x, y = p[0]-a, p[1]-b; p = V(a+x*c-y*q, b+x*q+y*c, p[2])
            return p+d
        return f
    def items(s, new, old=(), move={}, pose={}):
        return [(s.show.get(k) or s.pieces[k], s.tf(k, pose, move.get(k, (0, 0, 0))), o) for ks, o in ((old, True), (new, False)) for k in ks]
    def clash(s, pose, skip=()):
        """parts of different moving groups that run into each other in this pose"""
        def tris(k):
            f = s.tf(k, pose); return np.array([[f(p[0]), f(p[i]), f(p[i+1])] for p in (s.solid.get(k) or [f.p3 for f in s.pieces[k].faces]) for i in range(1, len(p)-1)])
        T = {k: tris(k) for k in s.pieces if k not in s.show}; out = []       # thin parts are only tested against closed boxes
        def pts(t): w = np.array([(a, b, 1-a-b) for a in (.02, .2, .4, .6, .8, .96) for b in (.02, .2, .4, .6, .8, .96) if a+b < 1]); return np.einsum("wj,tjk->twk", w, t).reshape(-1, 3)
        def skin(k):                                  # triangles that stay inside hollow outlines, too
            f = s.tf(k, pose); out = []
            for g in s.pieces[k].faces:
                q = Polygon(g.p2); L = [list(q.exterior.coords)[:3]] if len(g.p2) == 3 else [list(x.exterior.coords)[:3] for x in constrained_delaunay_triangles(q).geoms]
                out += [[f(g.O+g.U*x+g.V*y) for x, y in r] for r in L]
            return np.array(out)
        S = {k: pts(skin(k)) for k in T}
        for a, b in itertools.permutations(T, 2):
            if b not in s.solid or s.group[a] == s.group[b] or (a, b) in skip or (b, a) in skip: continue
            lo, hi = T[b].min((0, 1)), T[b].max((0, 1)); P = S[a][((S[a] > lo+.2) & (S[a] < hi-.2)).all(1)]
            if not len(P): continue
            v = T[b][None]-P[:, None, None]; l = np.linalg.norm(v, axis=3); num = np.einsum("pti,pti->pt", v[:, :, 0], np.cross(v[:, :, 1], v[:, :, 2]))
            den = l.prod(2)+(v[:, :, 0]*v[:, :, 1]).sum(2)*l[:, :, 2]+(v[:, :, 1]*v[:, :, 2]).sum(2)*l[:, :, 0]+(v[:, :, 2]*v[:, :, 0]).sum(2)*l[:, :, 1]
            w = abs(np.arctan2(num, den).sum(1)/(2*math.pi)); inside = P[w > .5]
            if len(inside) > 2: out.append((a, b, len(inside)))
        return out
    # ---- pages --------------------------------------------------------------------
    def plates(s, gap=1.8, cell=2.):
        for k, pc in s.pieces.items(): pc.label = f"{k}  {pc.name}"
        o = list(s.order); return pack([s.pieces[k] for k in sorted(s.pieces, key=lambda k: o.index(k) if k in o else -1)], gap=gap, cell=cell, **getattr(s, "turns", {}))
    def main(s, here):
        P = s.pieces; s.paint(); plates = s.plates(*s.packing); ST = s.steps; key = {id(pc): k for k, pc in P.items()}; n0 = 2+(len(ST)+bool(s.names)-1)//4
        page = {key[id(t[0])]: n for n, pg in enumerate(plates, n0+1) for t in pg}; total = n0+len(plates)
        for colour, tag in ((True, "coloured"), (False, "to-colour-in")):
            path = here / f"{s.file}-{tag}.pdf"; c = canvas.Canvas(str(path), pagesize=(PW*mm, PH*mm)); c.setTitle(f"{s.title} ({tag})"); acc = s.accent if colour else "#000000"
            for its, view, bx in s.cover: picture(c, its, view, *bx, colour, 11)
            text(c, 14, 188, s.title, 28, "Helvetica-Bold", acc); text(c, 14, 180, s.sub, 12); text(c, 14, 174.5, getattr(s, "inspired", ""), 8); text(c, 287, 201, cover_line(here), 8, align="r"); y = 168
            for t, L in s.intro(len(P), len(plates), colour):
                text(c, 14, y, t, 11, "Helvetica-Bold", acc); y -= 5.5
                for l in L: y = para(c, 14, y, l, 88)-.8
                y -= 3
            assert y > 5; legend(c, 14, 18); c.showPage()
            for n in range(4*(n0-1)):
                if n % 4 == 0: text(c, 10, 201, f"{s.title}   {n//4+2}/{total}   Building steps", 11, "Helvetica-Bold", acc)
                x, y = 10+141*(n % 2), 104-96*(n % 4//2)
                if n < len(ST):
                    h, need, its, view, words = ST[n]; step_box(c, x, y, 136, 92, n+1, h, words, its, view, colour, acc)
                    if need: text(c, x+132, y+84, "page "+", ".join(str(q) for q in sorted({page[k] for k in need})), 8, align="r")
                elif n == len(ST) and s.names:
                    text(c, x+4, y+84, "Where to find the parts", 13, "Helvetica-Bold", acc); q = y+78
                    for a, t in s.names: text(c, x+4, q, a, 8, "Helvetica-Bold"); text(c, x+24, q, t, 8); q -= 4
                    q -= 2
                    if getattr(s, "long_list", False): x += 141; q = y+78          # many pages: their list goes in the empty place on the right
                    for i, pg in enumerate(plates, n0+1): text(c, x+4, q, f"Page {i}", 8, "Helvetica-Bold"); q = para(c, x+24, q, ", ".join(sorted(key[id(t[0])] for t in pg)), 108, 8, 3.8)-.4
                    assert q > y-6, "parts list too long"
                if n % 4 == 3: c.showPage()
            for n, pg in enumerate(plates, n0+1): parts_page(c, s.title, "Parts", n, total, pg, colour)
            c.save(); export_png(path, here / f"png-{tag}"); print(path.name, total, "pages,", len(P), "parts; fit and overlap checks passed")

def _lines(g):
    if g.is_empty: return []
    return [e for e in (g.geoms if hasattr(g, "geoms") else [g]) if e.geom_type == "LineString" and e.length > .3]
