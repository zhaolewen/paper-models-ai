"""Shared by the monuments: folded skins with openings, box lids, iron lattice and stone drawings. x to the back, y to the right, z up."""
from robot import *

def sq(h, z, cx=0, cy=0): return boxsec(cx-h, cx+h, cy-h, cy+h, z)
def spans(x0, x1, n): return [(x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n) for i in range(n)]
def turn(p, k):
    """point turned k quarter turns round the vertical axis"""
    x, y, z = p
    for _ in range(k % 4): x, y = -y, x
    return (x, y, z)
def arc(a, z0, h, n):
    """points of an arch from (-a, z0) over the top to (a, z0)"""
    return [(-a*math.cos(math.pi*i/n), z0+h*math.sin(math.pi*i/n)) for i in range(n+1)]
VIEWS = [("front", 0, -1), ("back", 0, 1), ("left", 1, -1), ("right", 1, 1)]
def shapes(v, g, c): return [fl(v, list(q.exterior.coords)[:-1], c) for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > .8]
def trusses(quad, n, g, m=1):
    """dark openings between the bars of a lattice girder. quad: 4 flat points (bottom left, bottom right, top right, top left); g: width of a bar; m: girders side by side"""
    a, b, c, d = (np.array(p, float) for p in quad); out = []; L = lambda s, t: (a+(b-a)*s)*(1-t)+(d+(c-d)*s)*t
    for s0, s1 in spans(0, 1, m):
        for t0, t1 in spans(0, 1, n):
            p, q, r, s = L(s0, t0), L(s1, t0), L(s1, t1), L(s0, t1); k = (p+r+q+s)/4
            for e, f in ((p, q), (q, r), (r, s), (s, p)): out.append(Polygon([e, f, k]).buffer(-g/2, join_style=2))
    return [o for o in out if not o.is_empty]
def lattice(A, B, n, g, void, m=1):
    """lattice on all four sides of a square leg between the outlines A (below) and B (above)"""
    out = []; mid = np.mean(A+B, axis=0)
    for v, ax, sg in VIEWS:
        P = sorted((p for p in A), key=lambda p: p[ax]*sg)[-2:]; Q = sorted((p for p in B), key=lambda p: p[ax]*sg)[-2:]; o = 1-ax
        P.sort(key=lambda p: p[o]); Q.sort(key=lambda p: p[o])
        for t in trusses([(P[0][o], P[0][2]), (P[1][o], P[1][2]), (Q[1][o], Q[1][2]), (Q[0][o], Q[0][2])], n, g, m): out += shapes(v, t, void)
    return out
def around(f):
    """the same drawing on all four sides; f(view) gives the art"""
    return [a for v, *_ in VIEWS for a in f(v)]

class Monument(Robot):
    def skin(s, key, name, faces, colour, tabs=(), art=(), h=5.5):
        """flat faces in a row, each one folded to the next. faces: (points, direction of the printed side); tabs: pairs of points that get a glue flap"""
        pc = Piece("", "x"); F = []; near = lambda a, b: np.linalg.norm(V(*a)-V(*b)) < 1e-6
        for P, hint in faces:
            if not F: P = [V(*p) for p in P]; P = P if np.dot(normal(P), V(*hint)) > 0 else P[::-1]; F.append(pc.add(P)); continue
            e = [p for p in P if any(near(p, q) for q in F[-1].p3)]; assert len(e) == 2, (key, "faces must share one edge", len(e)); F.append(pc.hinge(F[-1], P, hint, *e))
        for a, b, *k in tabs:
            f = next(f for f in F if any((near(p, a) and near(q, b)) or (near(p, b) and near(q, a)) for p, q in zip(f.p3, f.p3[1:]+f.p3[:1]))); pc.edge_tab(f, a, b, h=k[0] if k else h)
        return s.reg(key, name, pc, colour, "body", art)
    def cover_box(s, key, name, T, z1, B, z0, colour, art=(), flaps=0, holes=(), corner=5):
        """box without a bottom: a top T = (x0, x1, y0, y1) at z1 and four sides down to B at z0; flaps: glue flaps at the lower edge, folded inside"""
        r = lambda q, z: [V(*p) for p in boxsec(*q, z)]; t, b = r(T, z1), r(B, z0); pc = Piece("", "x"); up = pc.add(t if normal(t)[2]*(z1-z0) > 0 else t[::-1]); m = np.mean(t+b, axis=0)
        for i in range(4):
            j = (i+1) % 4; P = [t[i], t[j], b[j], b[i]]; f = pc.hinge(up, P, np.mean(P, axis=0)*V(1, 1, 0)-m*V(1, 1, 0), t[i], t[j])
            pc.edge_tab(f, t[j], b[j], h=corner)
            if flaps: pc.edge_tab(f, b[i], b[j], h=flaps)
        for p, d in holes: s.hole(pc, key, p, d)
        return s.reg(key, name, pc, colour, "body", art)
    def spot(s, parent, child, x0, x1, y0, y1):
        """outline on the top of a box lid, for a part without a bottom of its own"""
        pc = s.pieces[parent]; f = pc.faces[0]; z = f.p3[0][2]; q = [f.flat(V(*p)) for p in boxsec(x0, x1, y0, y1, z)]; f.post = getattr(f, "post", [])+[(q+q[:1], None, "#000000", .16, False)]
        x, y = f.flat(V((x0+x1)/2, (y0+y1)/2, z)); pc.marks.append((x, y-.8, child, 5.5, 0, 0.))
    def sheet(s, key, name, P, hint, colour, art=()):
        """one flat layer"""
        P = [V(*p) for p in P]; P = P if np.dot(normal(P), V(*hint)) > 0 else P[::-1]; pc = Piece("", "x"); pc.add(P); return s.reg(key, name, pc, colour, "body", art)
    def simple(s, size, extra=(), need="Scissors, a craft knife, a ruler and glue."):
        s.names, s.joints, s.chains = [], {}, dict(body=[])
        s.intro = lambda n, p, colour: [("Size", list(size)), ("You need", [f"{n} parts on {p} pages. Print every page once.", "Paper: A4 printing paper, 160 g, for all pages.", need]),
            ("Before you start", ["Print at 'Actual size' / 100%, and check the 5 cm line on each page."]+([] if colour else ["Colour the parts first, before you cut them out."])+["Run an empty pen along a ruler over every fold line: then the folds get sharp.", "Grey flaps get glue. A thin outline with a letter shows where a part goes."]+list(extra))]

class Gate(Monument):
    """triumphal arch: half width W (y), half depth D (x), height H; big passage of half width a with its arch from z = za, height ha; two side passages b, zb, hb"""
    def gate(s, W, D, H, big, small, colour, inner, fronts, sides, vault, side=True, n=8, m=6, h=6):
        a, za, ha = big; b, zb, hb = small; cut = lambda w, a_, za_, ha_, k: [(-w, 0), (-a_, 0)]+arc(a_, za_, ha_, k)+[(a_, 0), (w, 0), (w, H), (-w, H)]
        F = lambda g: [(-g*D, g*y, z) for y, z in cut(W, a, za, ha, n)]; S = lambda g: [(g*x, g*W, z) for x, z in (cut(D, b, zb, hb, m) if side else [(-D, 0), (D, 0), (D, H), (-D, H)])]
        for g, k, name in ((1, "A", "front and right side"), (-1, "B", "back and left side")):
            T = [((-g*D, g*y0, 0), (-g*D, g*y1, 0)) for y0, y1 in ((-W, -a), (a, W))]+[((-g*D, -g*W, H), (-g*D, g*W, H)), ((-g*D, g*W, H), (g*D, g*W, H)), ((g*D, g*W, 0), (g*D, g*W, H))]
            T += [((g*x0, g*W, 0), (g*x1, g*W, 0)) for x0, x1 in ((-D, -b), (b, D))] if side else [((-D, g*W, 0), (D, g*W, 0))]
            s.skin(k, f"Walls, {name}", [(F(g), (-g, 0, 0)), (S(g), (0, g, 0))], colour, T, fronts+sides, h=h)
        p = [(y, z) for y, z in arc(a, za, ha, n)]; wall = lambda g: [(x, g*a, z) for x, z in (([(-D, 0), (-b, 0)]+arc(b, zb, hb, m)+[(b, 0), (D, 0), (D, za), (-D, za)]) if side else [(-D, 0), (D, 0), (D, za), (-D, za)])]
        faces = [(wall(-1), (0, 1, 0))]+[([(-D, *q), (D, *q), (D, *r), (-D, *r)], (0, -(q[0]+r[0]), 2*za-q[1]-r[1]-.01)) for q, r in zip(p, p[1:])]+[(wall(1), (0, -1, 0))]
        T = [((x, g*a, 0), (x, g*a, za)) for x in (-D, D) for g in (-1, 1)]+[((x, *q), (x, *r)) for x in (-D, D) for q, r in zip(p, p[1:])]
        T += [((x0, g*a, 0), (x1, g*a, 0)) for g in (-1, 1) for x0, x1 in (((-D, -b), (b, D)) if side else ((-D, D),))]
        s.skin("M", "Big passage", faces, inner, T, vault, h=5)
        if not side: return
        p = arc(b, zb, hb, m)
        for g, k in ((1, "N1"), (-1, "N2")):
            Y = sorted((g*a, g*W)); w = lambda q: [(q*b, y, z) for y, z in ((Y[0], 0), (Y[1], 0), (Y[1], zb), (Y[0], zb))]
            f = [(w(-1), (1, 0, 0))]+[([(q[0], Y[0], q[1]), (q[0], Y[1], q[1]), (r[0], Y[1], r[1]), (r[0], Y[0], r[1])], (-(q[0]+r[0]), 0, 2*zb-q[1]-r[1]-.01)) for q, r in zip(p, p[1:])]+[(w(1), (-1, 0, 0))]
            T = [((q*b, y, 0), (q*b, y, zb)) for y in Y for q in (-1, 1)]+[((q[0], y, q[1]), (r[0], y, r[1])) for y in Y for q, r in zip(p, p[1:])]+[((q*b, Y[0], 0), (q*b, Y[1], 0)) for q in (-1, 1)]
            s.skin(k, f"Side passage, {'right' if g > 0 else 'left'}", f, inner, T, vault, h=4.5)
def ring(a, za, ha, w, n=24):
    """stone ring round an arch"""
    return Polygon([(-a-w, za)]+arc(a+w, za, ha+w, n)+[(a+w, za), (a, za)]+arc(a, za, ha, n)[::-1]+[(-a, za)])
def stones(v, w, z0, z1, d, L, col):
    """joints between the blocks of stone"""
    out = []; z = z0; i = 0
    while z < z1:
        out.append(ln(v, (-w, z), (w, z), w=.12, c=col)); y = -w+(L/2 if i % 2 else L)
        while y < w: out.append(ln(v, (y, z), (y, min(z+d, z1)), w=.12, c=col)); y += L
        z += d; i += 1
    return out
