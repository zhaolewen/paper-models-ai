"""Construction shared by the detailed cars: a chassis with inner wheel walls and turning paper axles,
a body shell that is closed from below, and hollow wheels. Everything is printing paper.
Shapes are given at 1:20 in mm and enlarged by K to 1:18. x to the back, y to the right, z up from the road."""
import math
from papercraft import *
from robot import Robot
from reportlab.pdfgen import canvas

K, FLOOR, WY = 20/18, 6., 25.                       # enlargement, height of the floor, half distance of the inner wheel walls
AXLE, BEAR = 5., 5.8                                # axle and inside of the square bearing tube, real mm
TUBE, HOLE, BEAR2 = 8.4, 9., 9.4                    # the same for cars with lock=True: tubes rolled round a pencil, with flaps that fold open
DARK, PAPERCOL = "#2B2F33", "#F4F1EA"
interp = lambda x, P: float(np.interp(x, [p[0] for p in P], [p[1] for p in P]))
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
disc = lambda x, y, r, n=32: [(x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
ring = lambda p: list(p.exterior.coords)[:-1]

class Car:
    def __init__(s, spec):
        s.lock = False; s.__dict__.update(spec); s.pieces, s.at = {}, {}
    feet = (-41, -10, 21)                            # frames: the left end of each foot, real mm
    def wall(s, z): return s.half-s.tumble*(z-FLOOR)      # half width of the flat side at height z
    def reg(s, key, name, pc, comp=None):
        if comp: pc.comp = comp
        pc.name = name; pc.finish(); s.pieces[key] = pc; return pc
    def soften(s, pc):
        """rolled part: keep only the folds of the glue flaps"""
        t = [(q["p"], q["q"]) for q in pc.tabs]; pc.folds = [f for f in pc.folds if f in t]; pc.valleys = []
        for i, f in enumerate(pc.faces):
            for j in (i-1, i+1):
                if 0 <= j < len(pc.faces):
                    g = pc.faces[j]; c = [p for p in f.p2 if min(math.dist(p, q) for q in g.p2) < .01]
                    if len(c) == 2: f.soft.append(tuple(c))
    def flatpart(s, pc, P3, hint, u=(1, 0, 0)):
        P3 = [V(*p) for p in P3]
        if np.dot(normal(P3), V(*hint)) < 0: P3 = P3[::-1]
        return pc.add(P3, P3[0], P3[0]+V(*u)*10)
    def tabs(s, pc, f, P, Q, n=1, h=4.5, text="", keep=None):
        """n glue flaps on the line P-Q of face f; keep(middle point) gives the height, 0 for none"""
        P, Q = V(*P), V(*Q); c = np.mean([f.flat(p) for p in f.p3], axis=0)
        for i in range(n):
            a, b = P+(Q-P)*i/n, P+(Q-P)*(i+1)/n; hh = keep((a+b)/2) if keep else h
            if not hh: continue
            p, q = np.array(f.flat(a)), np.array(f.flat(b)); d = unit(q-p); out = (p+q)/2+V(d[1], -d[0])*.3
            if Polygon(f.p2).buffer(.001).contains(Polygon([tuple(out), tuple(out+d*.01), tuple(out+V(d[1], -d[0])*.01)])): p, q = q, p
            pc.tab(tuple(p), tuple(q), h=hh, text=text)
    def ends(s, f, t):                               # the edge in 3D of a glue flap
        return [next(P for P, p in zip(f.p3, f.p2) if math.dist(p, t[k]) < .01) for k in "pq"]
    def forward(s, pc, keep):
        """keep only the flaps that pass the test, and fold them the other way: open, like a flower"""
        q = []
        for t in pc.tabs:
            f = next((f for f in pc.faces if all(min(math.dist(p, t[k]) for p in f.p2) < .01 for k in "pq")), None)
            if t["text"] != "x": q.append(t); continue
            pc.folds.remove((t["p"], t["q"]))
            if keep(*s.ends(f, t)): t["text"] = ""; q.append(t); pc.valleys.append((t["p"], t["q"]))
        pc.tabs = q
    # ---- geometry -------------------------------------------------------------
    def build(s):
        s.K = K; k = lambda P: [tuple(float(c)*K for c in p) for p in P]
        W = s.wall; ztop = lambda x: interp(x, s.prof)
        xs, xw, (xt, zt), (xb, zb) = s.join, s.screen, s.tailtop, s.tailbot
        hood = [x for x, _ in s.prof if xs < x <= xw]
        half = [(x, y) for x, y in s.nose] + [(x, W(ztop(x))) for x in [xs]+hood] + [(x, w) for x, w in s.top]
        # T: bonnet, windscreen, roof and engine cover in one long sheet
        T = Piece("", "body"); out = Polygon(half+[(x, -y) for x, y in half[::-1] if y]); acc = 0; S0 = {}
        for (x0, z0), (x1, z1) in zip(s.prof, s.prof[1:]):
            q = Polygon(ring(out.intersection(box(x0, -99, x1, 99)))); q = ring(q if q.exterior.is_ccw else Polygon(ring(q)[::-1])); L = math.hypot(x1-x0, z1-z0)
            t = lambda x: (x-x0)/(x1-x0)
            f = Face([V(x, y, z0+(z1-z0)*t(x))*K for x, y in q], [((acc+L*t(x))*K, y*K) for x, y in q], "body"); T.faces.append(f); acc += L
            if len(T.faces) > 1: w = interp(x0, half[len(s.nose)-1:]); T.crease(T.faces[-2], f, ((acc-L)*K, -w*K), ((acc-L)*K, w*K))
        s.margin = lambda x: min([ztop(x)-a[1]-math.sqrt(max(0, a[2]**2-(x-a[0])**2)) for a in s.arch if abs(x-a[0]) < a[2]] or [9.])*K
        for a, b in zip(half, half[1:]):
            if a[0] < s.nose[-1][0]: continue
            f = next(f for f in T.faces if min(p[0] for p in f.p3)-.01 <= (a[0]+b[0])/2*K <= max(p[0] for p in f.p3)+.01)
            for g in (1, -1):
                hoodside = b[0] <= xw+.01
                s.tabs(T, f, V(a[0], g*a[1], ztop(a[0]))*K, V(b[0], g*b[1], ztop(b[0]))*K, max(1, round((b[0]-a[0])*K/(9 if hoodside else 18))), 4.5, "S" if hoodside else "E", (lambda m: 4.5 if s.margin(m[0]/K) > 8 else min(3., s.margin(m[0]/K)-.8)) if hoodside else lambda m: 4.5)
        s.reg("T", "Bonnet, windscreen, roof", T)
        # N: nose
        top = [(x, y, ztop(x)) for x, y in s.nose]; bot = [(x, y, FLOOR) for x, y in s.noseb]
        full = lambda P: k([(x, -y, z) for x, y, z in P[::-1] if y] + P)
        s.reg("N", "Nose", strip("", full(top), full(bot), "body", V(40, 0, 15)*K, closed=False, front="T", rear="floor", side="S", bottom="S", h=4.5))
        # S: sides with wheel arches (one flat sheet, bent only at the front), E: window sides
        arches = []
        for c, z, r in s.arch: arches.append(unary_union([Polygon(disc(c, z, r, 40)), box(c-r, 0, c+r, z)]))
        sh = s.shoulder; body = Polygon([(xs, FLOOR), (s.rise, FLOOR), (xb, zb), (xt, zt)] + s.fin + [(x, z) for x, z in sh[::-1][1 if not s.fin else 0:]] + [(x, ztop(x)) for x in hood[::-1][1:]] + [(xs, ztop(xs))])
        body = body.difference(unary_union(arches)); assert body.geom_type == "Polygon", body.geom_type
        for g, L in ((-1, "L"), (1, "R")):
            pt = lambda x, z: V(x, g*W(z), z)*K; pc = Piece("", "body"); f = s.flatpart(pc, [pt(x, z) for x, z in ring(body)], (0, g, 0))
            a, b, c, d = V(*top[-1][:1], g*top[-1][1], top[-1][2])*K, pt(xs, ztop(xs)), pt(xs, FLOOR), V(bot[-1][0], g*bot[-1][1], FLOOR)*K
            n = normal([a, b, c]); n = n if n[1]*g > 0 else -n
            if np.dot(n, d-a) < 0: h1 = pc.hinge(f, [a, b, c], (0, g, 0), b, c); h2 = pc.hinge(h1, [a, c, d], (0, g, 0), a, c)
            else: h1 = pc.hinge(f, [b, c, d], (0, g, 0), b, c); h2 = pc.hinge(h1, [a, b, d], (0, g, 0), b, d)
            fl = h2 if np.dot(n, d-a) < 0 else h1; s.tabs(pc, fl, d, c, 1, 4.5, "floor")
            e = [xs] + [v for c0, _, r in s.arch for v in (c0-r, c0+r)] + [s.rise]
            for x0, x1 in zip(e[::2], e[1::2]):
                if x1-x0 > 3: s.tabs(pc, f, pt(x0, FLOOR), pt(x1, FLOOR), max(1, round((x1-x0)*K/22)), 5, "floor")
            s.tabs(pc, f, pt(s.rise, FLOOR), pt(xb, zb), 1, 4.5, "floor")
            word = "left" if g < 0 else "right"; s.reg("S"+L, f"Side, {word}", pc)
            up = [V(x, g*w, ztop(x))*K for x, w in [(xw, W(ztop(xw)))]+s.top]; lo = [V(x, g*W(z), z)*K for x, z in sh]
            s.reg("E"+L, f"Window side, {word}", strip("", *((lo[::-1], up[::-1]) if g > 0 else (up[::-1], lo[::-1])), "body", V(110, 0, 20)*K, closed=False, h=4.5, **{"front" if g > 0 else "rear": "S"}))
            for i, (c0, z0, r) in enumerate(s.arch, 1):  # A: wheel arch linings
                P = [(c0-r, FLOOR+.4), (c0-r, z0)] + [(c0-r*math.cos(math.radians(18*j)), z0+r*math.sin(math.radians(18*j))) for j in range(1, 10)] + [(c0+r, z0), (c0+r, FLOOR+.4)]
                q = strip("", k([(x, g*WY, z) for x, z in P]), [V(x, g*(W(z)-.25), z)*K for x, z in P], "arch", V(c0, g*36, 3000), closed=False, front="C", rear="S", h=4, hf=3.5)
                q.tabs = [t for t in q.tabs if t["text"] == "C" or s.margin(s.xof(q, t)) > 6.5]; q.folds = [(t["p"], t["q"]) for t in q.tabs]; s.soften(q)
                s.reg(f"A{i}{L}", f"Wheel arch, {('front', 'rear')[i-1]} {word}", q)
            if s.fin and s.lock:
                zw = min(z for _, z in s.wing); q = [(x, interp(x, sh)) for x in (s.fin[-1][0], xt)]; cut = Polygon(q+list(s.fin)).difference(box(min(x for x, _ in s.wing)-.2, zw-.1, 999, 999)); q = ring(cut if cut.exterior.is_ccw else Polygon(ring(cut)[::-1]))
                pc = Piece("", "body"); y = lambda z: g*(W(z)-.3); f = s.flatpart(pc, [V(x, y(z), z)*K for x, z in q], (0, -g, 0)); a, b = [V(x, y(interp(x, sh)), interp(x, sh))*K for x in (s.fin[-1][0], xt)]
                u = [(V(x, g*interp(x, s.top), ztop(x))*K-p)*.62 for x, p in ((s.fin[-1][0], a), (xt, b))]; pc.hinge(f, [a, b, b+u[1], a+u[0]], (0, 0, 1), a, b); s.reg("V"+L, f"Inside of the fin, {word}", pc)
            elif s.fin:
                pc = Piece("", "body"); ff = [(x, z) for x, z in s.fin]; base = [(x, interp(x, sh)) for x in (s.fin[-1][0], xt)]; P = base+ff
                y = lambda z: g*(W(z)-.3); f = s.flatpart(pc, [V(x, y(z), z)*K for x, z in P], (0, -g, 0)); a, b = [V(x, y(z), z)*K for x, z in base]
                s.tabs(pc, f, a, b, 1, 5, "E"); s.reg("V"+L, f"Inside of the fin, {word}", pc)
        # B: back panel
        yb = [(-W(zb), xb, zb), (-W(zt), xt, zt), (-s.top[-1][1], *s.prof[-1]), (s.top[-1][1], *s.prof[-1]), (W(zt), xt, zt), (W(zb), xb, zb)]
        P = [V(x, y, z)*K for y, x, z in yb]; pc = Piece("", "body"); f = s.flatpart(pc, P, (1, 0, 0), (0, 1, 0))
        for i, (t, n) in enumerate((("S", 1), ("E", 1), ("T", 3), ("E", 1), ("S", 1), ("floor", 3))): s.tabs(pc, f, P[i], P[(i+1) % 6], n, 4.5, t)
        s.reg("B", "Back", pc)
        # C: chassis floor with the inner wheel walls
        pc = Piece("", "floor"); o = [(x, y) for x, y in s.noseb]+[(xs, W(FLOOR)), (s.rise, W(FLOOR))]
        o = Polygon(o+[(x, -y) for x, y in o[::-1] if y]).buffer(-.35, join_style=2); o = o.union(box(s.rise-1, -W(FLOOR)+.35, s.rise, W(FLOOR)-.35))
        for c0, z0, r in s.arch:
            for g in (1, -1): o = o.difference(box(c0-r, min(g*WY, g*99), c0+r, max(g*WY, g*99)))
        f = s.flatpart(pc, [V(x, y, FLOOR)*K for x, y in ring(o)], (0, 0, -1)); w = W(zb)-.35; v = W(FLOOR)-.35
        bear = BEAR2 if s.lock else BEAR; a, b = V(s.rise, -v, FLOOR)*K, V(s.rise, v, FLOOR)*K; pc.hinge(f, [a, b, V(xb-.4, w, zb)*K, V(xb-.4, -w, zb)*K], (0, 0, -1), a, b); h = (bear+.9)/2
        for c0, z0, r in s.arch:
            for g in (1, -1):
                rr = r-.55; D = [(c0-rr, FLOOR), (c0+rr, FLOOR)] + [(c0+rr*math.cos(math.radians(9*j)), z0+rr*math.sin(math.radians(9*j))) for j in range(21)]
                D = [V(x, g*WY, z)*K for x, z in D]; q = pc.hinge(f, D, (0, g, 0), D[0], D[1])
                pc.cuts.append([q.flat(V(c0*K+i, g*WY*K, z0*K+j)) for i, j in R(-h, -h, h, h)])
        if s.lock:                                    # slots for the feet of the frames
            pc.cuts += [[f.flat(V(x*K+i, y+j, FLOOR*K)) for i, j in R(-.6, -.6, .6, 20.6)] for x in s.frames for y in s.feet]
        s.reg("C", "Chassis: floor and inner wheel walls", pc)
        # R: frames that keep the shell in shape
        for i, x in enumerate(s.frames, 1):
            z = interp(x, sh); w = interp(x, s.top); P = [(-W(FLOOR), FLOOR), (W(FLOOR), FLOOR), (W(z), z), (w, ztop(x)), (-w, ztop(x)), (-W(z), z)]
            P = ring(Polygon(P).buffer(-.35, join_style=2)); P = [V(x, y, z)*K for y, z in P]; pc = Piece("", "frame"); f = s.flatpart(pc, P, (-1, 0, 0), (0, 1, 0))
            for a, b in zip(P, P[1:]+P[:1]):
                mid = (a+b)/2/K; low = abs(b[2]-a[2]) < .01 and mid[2] < 10; t = "C" if low else "T" if abs(mid[1]) < 1 else "S" if mid[2] < z-3 else "E"
                if low and s.lock:
                    for y in s.feet: s.tabs(pc, f, V(a[0], y, a[2]), V(a[0], y+20, a[2]), 1, 6.5, "C")
                    continue
                s.tabs(pc, f, a, b, 3 if low else 2 if t in "TS" else 1, 4, t)
            s.reg(f"R{i}", f"Frame {i}", pc)
        # wheels: outer face O, second layer L, inner face I, tyre Y; axle X in a square tube Q
        for i, (c0, r, width, face) in enumerate(s.wheel, 1):
            z = r; yo = face*K; yi = yo-width*K; X, Z, rr = c0*K, r*K, r*K
            for g, W_ in ((-1, "L"), (1, "R")):
                circ = lambda y, q, n=48: [V(X+q*math.cos(2*math.pi*j/n), g*y, Z+q*math.sin(2*math.pi*j/n)) for j in range(n)]
                nm = f"{('front', 'rear')[i-1]} {'left' if g < 0 else 'right'}"
                for key, y, q, sg, t in (("O", yo, rr, g, "Wheel face"), ("L", yi+.25 if s.lock else yo-.25, rr-4.3, g, "Second layer"), ("I", yi, rr, -g, "Wheel inside")):
                    pc = Piece("", {"O": "rim", "L": "frame", "I": "wheelin"}[key]); f = s.flatpart(pc, circ(y, q), (0, sg, 0))
                    if key != "O": pc.holes.append((*f.flat(V(X, g*y, Z)), HOLE if s.lock else AXLE+.2))
                    s.reg(f"{key}{i}{W_}", f"{t}, {nm}", pc)
                q = strip("", circ(yi+.2, rr-.3, 24), circ(yo-.4, rr-.3, 24), "tyre", V(X, g*(yi+yo)/2, Z), rear="", front="", side="", h=3.5)
                for f in q.faces:
                    for y in (yi+.2, yo-.4): e = [p for p in f.p3 if abs(abs(p[1])-y) < .01]; s.tabs(q, f, e[0], e[1], 1, 3.1)
                q.tabs = q.tabs; s.soften(q); s.reg(f"Y{i}{W_}", f"Tyre, {nm}", q)
            L = 2*(yi-.8); b = bear/2+.2; sq = [(-b, -b), (b, -b), (b, b), (-b, b)]
            s.reg(f"Q{i}", f"Axle tube, {('front', 'rear')[i-1]}", strip("", [V(X+u, -L/2, Z+v) for u, v in sq], [V(X+u, L/2, Z+v) for u, v in sq], "bearing", V(X, 0, Z), h=4.5))
            if s.lock:
                e = yi+.5; h = Robot(file="", title="", sub="", accent=DARK); h.tube(f"X{i}", f"Axle, {('front', 'rear')[i-1]}", (X, -e, Z), (X, e, Z), TUBE, 72, ""); s.pieces[f"X{i}"] = h.pieces[f"X{i}"]; s.pieces[f"X{i}"].comp = "axle"; s.at.update(h.show); continue
            La = 2*(yo-.7); pc = Piece("", "axle"); s.flatpart(pc, [V(0, 0, 0), V(La, 0, 0), V(La, 80, 0), V(0, 80, 0)], (0, 0, 1)); s.reg(f"X{i}", f"Axle, {('front', 'rear')[i-1]}: roll up", pc)
            s.at[f"X{i}"] = Piece("axle", "axle"); a = strip("", [V(X+AXLE/2*math.cos(j*math.pi/4), -La/2, Z+AXLE/2*math.sin(j*math.pi/4)) for j in range(8)], [V(X+AXLE/2*math.cos(j*math.pi/4), La/2, Z+AXLE/2*math.sin(j*math.pi/4)) for j in range(8)], "axle", V(X, 0, Z)); s.at[f"X{i}"] = a
        # G: rear wing, M: mirrors
        if s.fin:
            y = (W(50)-.75)*K; sec = [V(x, 0, z)*K for x, z in s.wing]; s.reg("G", "Rear wing", strip("", [p+V(0, -y, 0) for p in sec], [p+V(0, y, 0) for p in sec], "body", np.mean(sec, axis=0), rear="V", front="V", h=4) if not s.lock else s.wing2())
        for g, L in ((-1, "L"), (1, "R")):
            E_ = s.pieces["E"+L]; x0, x1, z0, z1, d = s.mirror
            def on(x, z):                             # point of the window side at x, z
                for f in E_.faces:
                    if abs(f.n[1]) < .1: continue
                    y = f.p3[0][1]-(f.n[0]*(x*K-f.p3[0][0])+f.n[2]*(z*K-f.p3[0][2]))/f.n[1]; p = V(x*K, y, z*K)
                    if Polygon(f.p2).buffer(.01).covers(Polygon([(a+u*.001, b+v*.001) for a, b in [f.flat(p)] for u, v in ((0, 0), (1, 0), (0, 1))])): return p
                raise AssertionError("mirror misses the window side")
            a = [on(x, z) for x, z in R(x0, z0, x1, z1)]; yo = g*(max(abs(p[1]) for p in a)+d*K); c = [V(p[0]+dx*K, yo, (p[2]/K+dz)*K) for p, dx, dz in zip(a, (1.6, 0, 0, 1.6), (.8, .8, 0, 0))]; s.foot = getattr(s, "foot", {}); s.foot[L] = a
            pc = strip("", a, c, "mirror", (np.mean(a, axis=0)+np.mean(c, axis=0))/2, front="x" if s.lock else "E", h=4 if s.lock else 3.2)
            if s.lock: s.forward(pc, lambda p, q: abs(p[2]-q[2]) < .6)
            f = max(pc.faces, key=lambda f: sum(any(np.allclose(p, q) for q in c) for p in f.p3)*10+Polygon(f.p2).area/100); e = [p for p in f.p3 if any(np.allclose(p, q) for q in c)][:2]
            cap = pc.hinge(f, c, (0, g, 0), e[0], e[1])
            for p, q in zip(cap.p3, cap.p3[1:]+cap.p3[:1]):
                if not (any(np.allclose(p, t) for t in e) and any(np.allclose(q, t) for t in e)): s.tabs(pc, cap, p, q, 1, 2.8)
            if s.lock:
                f = max(E_.faces, key=lambda f: abs(f.n[1]) > .1 and sum(Polygon(f.p2).buffer(.05).contains(Polygon([(u+.001*i, v+.001*j) for u, v in [f.flat(p)] for i, j in ((0, 0), (1, 0), (0, 1))])) for p in a)); E_.cuts.append([f.flat(p) for p in a])
            s.reg("M"+L, f"Mirror, {'left' if g < 0 else 'right'}", pc)
    def wing2(s):
        """wing that rests on the insides of the fins; flaps under its ends go between the two layers of each fin"""
        zw = min(z for _, z in s.wing); sec = lambda g: [V(x, g*(s.wall(z)-.3), z)*K for x, z in s.wing]
        pc = strip("", sec(-1), sec(1), "body", V(np.mean([x for x, _ in s.wing]), 0, np.mean([z for _, z in s.wing]))*K, h=7, rear="x", front="x")
        s.forward(pc, lambda p, q: max(p[2], q[2]) < (zw+1.1)*K and abs(p[0]-q[0]) > 6); return pc
    def xof(s, q, t):
        for f in q.faces:
            for i in range(len(f.p2)):
                a, b = f.p2[i-1], f.p2[i]
                if min(math.dist(a, t["p"])+math.dist(b, t["q"]), math.dist(a, t["q"])+math.dist(b, t["p"])) < .01: return (f.p3[i-1][0]+f.p3[i][0])/2/K
    # ---- painting --------------------------------------------------------------
    def paint(s):
        base = dict(body=s.colour, mirror=s.colour, arch=DARK, floor="#B4BAC0", tyre=DARK, rim=DARK, wheelin=DARK, frame="#FFFFFF", bearing="#FFFFFF", axle="#FFFFFF")
        up = lambda kw: dict(kw, pts=[(a*K, b*K) for a, b in kw["pts"]])
        for key, pc in s.pieces.items():
            for f in pc.faces:
                f.fill = base[pc.comp] if pc.comp != "floor" or abs(f.n[2]) > .5 else DARK
                for v, kw in s.art.get(key[0], []): mark(f, v, **up(kw))
                if key[0] == "O": i = int(key[1])-1; [mark(f, "side", **up(kw)) for kw in s.rim(s.wheel[i][0], s.wheel[i][1])]
                if key[0] == "E" and not s.lock: mark(f, "side", [(p[0], p[2]) for p in s.foot[key[1]]], stroke="#000000", w=.2)
            if pc.comp == "body" and key[0] in s.plates:
                for y, x, z, t, size in s.plates[key[0]]:
                    f = pc.faces[0]; a, b = f.flat(V(x, y, z)*K), f.flat(V(x, y+1, z)*K); pc.marks.append((*a, t, size, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))))
        for i, f in enumerate(s.pieces["C"].faces):       # which end is the front; no glue where the wheels are
            if i == 0: p = f.flat(V(12, 0, FLOOR)*K); q = f.flat(V(12, 1, FLOOR)*K); s.pieces["C"].marks.append((*p, "FRONT", 8, math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))+180))
            if i == 0:
                for n, x in enumerate(s.frames if not s.lock else (), 1): mark(f, "bot", [(x*K, -30*K), (x*K, 30*K)], closed=False, stroke="#000000", w=.3)
        for a in s.at.values():
            for f in a.faces: f.fill = "#E9C46A"
    def items(s, new, old=(), move={}):
        def it(k, o): d = V(*move.get(k, (0, 0, 0))); return (s.at.get(k) or s.pieces[k], (lambda p: p+d), o)
        return [it(k, True) for k in old]+[it(k, False) for k in new]
    # ---- steps and pages ---------------------------------------------------------
    def steps(s):
        S = list(s.pieces); by = lambda c: [k for k in S if k[0] in c]; wheels = by("OLIY"); shell = by("TNSEB"); I = s.items; one = ["O1R", "L1R", "I1R", "Y1R"]
        fin = by("V"); wing = by("G")
        if s.lock: return s.steps2(by, wheels, shell, fin, wing)
        spread = {"O1R": (0, 42, 0), "L1R": (0, 22, 0), "I1R": (0, -24, 0)}
        return [
        ("Wheels", wheels, I(one, move=spread), (62, 14), "Roll the tyre strips Y round a pen, close them to rings and fold all the small flaps in. Cut the holes in L and I exactly. Glue the wheel face O on one side of the ring, flat on the table. Glue the second layer L inside, on the back of O: it just fits between the flaps, so its hole is in the middle. Then glue the inside I on the other side. 1 is front, 2 is rear; the rear wheels are wider."),
        ("Axles", by("XQ"), I(["X1", "X2", "Q1", "Q2"], move={"X1": (0, 0, 22), "X2": (0, 0, 22)}), (55, 28), f"Roll the axle strips X as tightly as you can round a toothpick and glue the last 2 cm. The long side of the strip is the length of the axle. Stop when the roll is {AXLE:.0f} mm thick and just fits the holes in the wheels; cut off what is left. Pull the toothpick out. Fold and glue the square tubes Q. The axles must turn very easily inside them."),
        ("Chassis", ["C"], I(["C", "Q1", "Q2"]), (35, 32), "Cut out the four square holes and fold the round walls straight up, with the printed side to the wheels. Push the tubes Q through the holes, sticking out equally far on both sides, and glue them. Look from above: both tubes must be exactly square to the floor. This decides whether the car drives straight."),
        ("Sides and wheel arches", by("S")+by("A")+fin, I(["SR"]+[k for k in by("A")+fin if k[-1] == "R"], move={"A1R": (0, -22, 0), "A2R": (0, -22, 0), "VR": (0, -14, 0)}), (150, 18), "Roll the arch strips A gently round a thick pen, printed side in. Fold the flaps marked S outwards and glue them behind the arch openings, edge to edge. Fold the flaps marked C inwards: they stay free for now." + (" Glue the inside V on the back of each fin, with its flap free." if fin else "")),
        ("Roof and window sides", ["T", "EL", "ER"], I(["T", "EL", "ER"], move={"EL": (0, -14, -4), "ER": (0, 14, -4)}), (35, 32), "Bend T gently at its lines, over a table edge, until it has the shape in the picture. Glue the flaps marked E behind the window sides, beginning at the windscreen and going back one flap at a time. The box drawn on each window side is the place of the mirror."),
        ("Body shell", ["N", "B", "R1", "R2"], I(shell+fin), (35, 24), "Glue the sides S to T and E, beginning at the front of the windscreen. Then add the nose N and the back B. Turn the shell over and glue in the frames R1 under the line at the top of the windscreen and R2 under the line at the back of the roof. They keep the body straight. Let it dry upside down." + (" Glue the free flaps of V on the deck." if fin else "")),
        ("Close the body", [], I(["C", "Q1", "Q2"]+shell+fin, move={k: (0, 0, 34) for k in shell+fin}), (35, 6), "Test first: lower the shell over the chassis until the walls stand behind the wheel arches. Put glue on the lower flaps of the frames and lower the shell again: the frames stand on the two lines, which are drawn under the floor, so prick them through first. Then glue the flaps marked C on the walls, reaching in through the wheel openings, and last all the flaps marked floor under the chassis. Every joint can be pressed with a finger."),
        ("Put the wheels on", [], I(wheels+["X1", "X2"], shell+fin, {k: (0, 34, 0) for k in wheels if k[-1] == "R"}), (35, 14), "Glue the end of each axle into one wheel, up to the wheel face, and check that it stands square. Slide the axle through its tube. Put a little glue in the second wheel and push it on. Leave half a millimetre of play. No glue on the tubes: the axles must turn."),
        ("Wing and mirrors" if wing else "Mirrors", wing+by("M"), I(wing+by("M"), shell+fin+wheels), (145, 24) if wing else (35, 20), ("Fold the wing G into a flat tube and glue it. Fold its end flaps in and glue it between the two fins, level with their top. " if wing else "") + "Fold the mirrors into small boxes and glue them in the boxes drawn on the window sides, glass to the back. Give the car a push on a smooth table. If it pulls to one side, turn one wheel a little on its axle before the glue is hard."),
        ]
    def steps2(s, by, wheels, shell, fin, wing):
        """steps for lock=True"""
        I = s.items; M = by("M"); cups = by("LIY"); faces = by("O"); right = lambda K: [k for k in K if k[-1] == "R"]; unit_ = wing+fin
        return [
        ("Wheels", cups, I(["L1R", "I1R", "Y1R"], move={"L1R": (0, 26, 0), "I1R": (0, -26, 0)}), (62, 14), "Cut the holes in I and L. Roll the tyre strips Y round a pen, close them to rings and fold all the small flaps in. Glue I on one side of the ring, flat on the table. Glue L inside, on I: it just fits between the flaps, so that the holes meet. Each wheel is now an open cup. Keep the wheel faces O for step 8. 1 is front, 2 is rear."),
        ("Axles", by("XQ"), I(["X10", "X20", "Q1", "Q2"], move={"X10": (0, 0, 26), "X20": (0, 0, 26)}), (55, 28), "Snip between the small flaps of X. Roll X round a pencil, the way the arrows point, with the printed side out. Glue the last turn and take out the pencil. Keep the flaps straight for now. Fold and glue the square tubes Q. X must turn very easily inside Q: if it doesn't, roll it tighter."),
        ("Chassis", ["C"], I(["C", "Q1", "Q2"]), (35, 32), "Cut out the four square holes and the six slots. Fold the round walls straight up, with the printed side to the wheels. Push the tubes Q through the holes, sticking out equally far on both sides, and glue them. Look from above: both tubes must be exactly square to the floor. This decides whether the car drives straight."),
        ("Sides and wheel arches", by("S")+by("A"), I(["SR"]+right(by("A")), move={"A1R": (0, -22, 0), "A2R": (0, -22, 0)}), (150, 18), "Roll the arch strips A gently round a thick pen, printed side in. Fold the flaps marked S outwards and glue them behind the arch openings, edge to edge. Fold the flaps marked C inwards: they stay free for now."),
        ("Roof, windows and mirrors", ["T", "EL", "ER"]+M, I(["T", "EL", "ER"]+M, move={"EL": (0, -14, -4), "ER": (0, 14, -4), "ML": (0, -30, -4), "MR": (0, 30, -4)}), (35, 32), "Fold the mirrors M into small boxes, glass to the back. Push their two long flaps through the holes in the window sides E, fold them open and glue them behind E. Bend T gently at its lines over a table edge. Glue its flaps marked E behind the window sides, from the windscreen back, one at a time."),
        ("Body shell", ["N", "B", "R1", "R2"], I(shell+M), (35, 24), "Glue the sides S to T and E, beginning at the front of the windscreen. Then add the nose N and the back B. Turn the shell over and glue in the frames: R1 under the fold at the top of the windscreen, R2 under the fold at the back of the roof. Leave their three long feet free. Let it dry upside down."),
        ("Close the body", [], I(["C", "Q1", "Q2", "R1", "R2"]+shell+M, move={k: (0, 0, 36) for k in shell+M+["R1", "R2"]}), (35, 6), "Test first: lower the shell over the chassis and push the feet of the frames through the slots. Then turn the car over, fold the feet flat and glue them under the floor. Glue the flaps marked C on the walls, reaching in through the wheel openings, and last all the flaps marked floor. Every joint can be pressed with a finger."),
        ("Put the wheels on", faces, I(right(wheels)+["X1", "X2"], shell+M+["C"], {k: (0, 52 if k[0] == "O" else 22, 0) for k in right(wheels)} | {"X1": (0, 22, 0), "X2": (0, 22, 0)}), (35, 14), "Push one end of X through the hole of a wheel. Fold its flaps open inside the wheel, like a flower, and glue them on L. Slide X through its tube and do the same with the other wheel. The wheels need about 1 mm of play. No glue in the tubes: the axles must turn. Glue the faces O on last: they lock the flaps."),
        ("Rear wing", unit_, I(unit_, shell+M+wheels, {k: (0, 0, 26) for k in unit_}), (145, 24), "Fold the wing G into a flat tube and glue it. Stand it on the insides V, fold its end flaps down and glue them on the back of V. Slide this bridge between the two fins. Glue V on the fins, with the flaps of the wing in between, and its feet on the deck. Push the car over a smooth table: it should roll straight."),
        ]
    def main(s, here, order=(), cell=2.):
        s.build(); s.paint(); P = s.pieces
        for k, pc in P.items(): pc.label = f"{k}  {pc.name}"
        plates = pack([P[k] for k in sorted(P, key=lambda k: list(order).index(k) if k in order else -1)], gap=1.6, cell=cell)
        key = {id(pc): k for k, pc in P.items()}; page = {key[id(t[0])]: n for n, pg in enumerate(plates, 5) for t in pg}; total = 4+len(plates); ST = s.steps()
        every = [k for k in P if k[0] in "TNSEBVGMCOIYA"]
        for colour, tag in ((True, "coloured"), (False, "to-colour-in")):
            path = here / f"{s.file}-{tag}.pdf"; c = canvas.Canvas(str(path), pagesize=(PW*mm, PH*mm)); c.setTitle(f"{s.title} ({tag})"); acc = s.accent if colour else "#000000"
            picture(c, s.items(every), (32, 20), 105, 72, 184, 112, colour, 9); picture(c, s.items(every), (148, 22), 205, 8, 84, 58, colour, 12)
            text(c, 14, 188, s.title, 28, "Helvetica-Bold", acc); text(c, 14, 180, "1:18 paper car with turning wheels, for adults", 12); text(c, 14, 174.5, getattr(s, "inspired", ""), 8); text(c, 287, 201, cover_line(here), 8, align="r"); y = 168
            def block(t, L):
                nonlocal y; text(c, 14, y, t, 11, "Helvetica-Bold", acc); y -= 5.5
                for l in L: y = para(c, 14, y, l, 88)-.8
                y -= 3
            block("Size", [s.size, f"{len(P)} parts on {len(plates)} pages. Print every page once."])
            block("You need", ["Paper: A4 printing paper, 160 g, for all pages.", f"Tools: scissors, craft knife, steel ruler, white glue, and a {'round pencil' if s.lock else 'toothpick'} to roll the axles on."])
            block("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold with a ruler and an empty pen before you cut.", "Grey flaps are hidden inside. The letter on a flap names the part it is glued to.", "L and R are the driver's left and right. 1 is front, 2 is rear.", "With 80 g paper the body is soft: use 120 g or more."])
            legend(c, 118, 26); c.showPage()
            for p in range(3):
                text(c, 10, 201, f"{s.title}   {p+2}/{total}   Building steps", 11, "Helvetica-Bold", acc)
                for i in range(4):
                    n = p*4+i; x, y = 10+141*(i % 2), 104-96*(i//2)
                    if n < len(ST):
                        h, need, its, view, words = ST[n]; step_box(c, x, y, 136, 92, n+1, h, words, its, view, colour, acc)
                        if need: text(c, x+132, y+84, "page "+", ".join(str(q) for q in sorted({page[k] for k in need})), 8, align="r")
                if p == 2:
                    text(c, 155, 192, "Where to find the parts", 13, "Helvetica-Bold", acc); y = 183
                    for a, t in [("T", "bonnet, windscreen, roof, engine cover"), ("S  E", "sides, window sides"), ("N  B", "nose, back"), ("C", "chassis"), ("A", "wheel arches"), ("R", "frames inside the body"), ("Q  X", "axle tubes, axles"), ("O L I Y", "wheel faces, second layers, insides, tyres"), ("M", "mirrors")]+([("V  G", "insides of the fins, rear wing")] if s.fin else []): text(c, 155, y, a, 10, "Helvetica-Bold"); text(c, 173, y, t, 10); y -= 5.6
                    y -= 5
                    for n, pg in enumerate(plates, 5): text(c, 155, y, f"Page {n}", 10, "Helvetica-Bold"); y = para(c, 173, y, ", ".join(sorted(key[id(t[0])] for t in pg)), 112, 10, 5)-.8
                    assert y > 10, "parts list too long"
                    picture(c, s.items(every), (90, 6), 14, 14, 125, 70, colour, 10)
                c.showPage()
            for n, pg in enumerate(plates, 5): parts_page(c, s.title, "Parts", n, total, pg, colour)
            c.save(); export_png(path, here / f"png-{tag}"); print(path.name, total, "pages,", len(P), "parts; fit and overlap checks passed")
