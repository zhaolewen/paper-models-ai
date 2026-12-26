"""Toolkit for detailed paper models: unfold 3D shapes into flat parts, project
markings onto them, pack them on A4 and draw 3D pictures from the same shapes.
Axes: x to the back, y to the right-hand side of the pilot, z up. Millimetres."""
import math, io, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2]))
from versions import cover_line
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, LineString, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

INK = "#39424A"
V = lambda *a: np.array(a, float)
unit = lambda a: a / np.linalg.norm(a)
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))

def normal(p):
    n = np.zeros(3)                         # Newell: fine for any flat polygon
    for a, b in zip(p, p[1:] + p[:1]): n += np.cross(a, b)
    return unit(n)

def dedupe(p):
    out = [q for i, q in enumerate(p) if np.linalg.norm(q - p[i - 1]) > 1e-6]
    return out


class Face:
    def __init__(self, p3, p2, comp):
        self.p3, self.p2, self.comp = p3, p2, comp
        n = normal(p3); a, b = np.array(p2[0]), np.array(p2[1])
        t = unit(b - a); u3 = unit(p3[1] - p3[0]); v3 = np.cross(n, u3)
        # 3D directions of the flat x and y axes, and of the flat origin
        self.U = u3 * t[0] - v3 * t[1]; self.V = u3 * t[1] + v3 * t[0]
        self.O = p3[0] - self.U * a[0] - self.V * a[1]; self.n = n
        self.art, self.soft, self.fill, self.layer, self.layers = [], [], '#FFFFFF', 0, {}
    def flat(self, P):
        return float(np.dot(P - self.O, self.U)), float(np.dot(P - self.O, self.V))


def unfold_onto(p3, P, Q, p, q):
    """Flat positions of polygon p3 (anticlockwise from outside) whose edge P->Q sits at p->q."""
    n = normal(p3); u = unit(Q - P); v = np.cross(n, u)
    p, q = np.array(p), np.array(q); t = unit(q - p); w = V(-t[1], t[0])
    return [tuple(p + t * np.dot(r - P, u) + w * np.dot(r - P, v)) for r in p3]


class Piece:
    def __init__(self, name, comp, copies=""):
        self.name, self.comp, self.copies = name, comp, copies
        self.faces, self.tabs, self.folds, self.valleys, self.holes = [], [], [], [], []
        self.board, self.marks, self.cuts, self.lines = False, [], [], []

    def add(self, p3, P=None, Q=None, p=(0, 0), q=None):
        p3 = [np.array(r, float) for r in p3]
        if P is None: P, Q = p3[0], p3[1]
        if q is None: q = (p[0] + np.linalg.norm(Q - P), p[1])
        f = Face(p3, unfold_onto(p3, P, Q, p, q), self.comp); self.faces.append(f); return f

    def crease(self, f, g, p, q):
        """fold line between two faces; dotted when it folds towards you"""
        ang = math.degrees(math.acos(max(-1, min(1, float(np.dot(f.n, g.n))))))
        if ang < 4: f.soft.append((p, q)); g.soft.append((p, q)); return
        c = np.mean(g.p3, axis=0) - np.mean(f.p3, axis=0)
        (self.valleys if np.dot(f.n, c) > .01 else self.folds).append((p, q))

    def hinge(self, f, p3, hint, P, Q):
        """add face p3 (printed side towards hint) joined to face f along the edge P-Q"""
        p3 = [np.array(t, float) for t in p3]; P, Q = np.array(P, float), np.array(Q, float)
        if np.dot(normal(p3), V(*hint)) < 0: p3 = p3[::-1]
        k = next(i for i, t in enumerate(p3) if np.allclose(t, P))
        if not np.allclose(p3[(k + 1) % len(p3)], Q): P, Q = Q, P
        g = self.add(p3, P, Q, f.flat(P), f.flat(Q)); self.crease(f, g, f.flat(P), f.flat(Q)); return g

    def edge_tab(self, f, P, Q, **k):
        """glue flap on the edge P-Q of face f"""
        P, Q = np.array(P, float), np.array(Q, float)
        i = next(i for i, t in enumerate(f.p3) if np.allclose(t, P))
        if not np.allclose(f.p3[(i + 1) % len(f.p3)], Q): P, Q = Q, P
        self.tab(f.flat(P), f.flat(Q), **k)

    def tab(self, p, q, h=4.5, text="", ins=1.0, slope=.55):
        if math.dist(p, q) < 2.6: return
        self.tabs.append(dict(p=p, q=q, h=h, text=str(text), ins=ins, slope=slope)); self.folds.append((p, q))

    @staticmethod
    def tabpoly(t, h, ins, slope):
        p, q = np.array(t["p"]), np.array(t["q"]); L = np.linalg.norm(q - p); u = (q - p) / L; n = V(u[1], -u[0])
        ins = min(ins, L * .1); a, b = p + u * ins * .4, q - u * ins * .4
        k = min(ins * .6 + h * slope, L * .38)
        return [tuple(p), tuple(q), tuple(b - u * k + n * h), tuple(a + u * k + n * h)]

    def finish(self):
        """shrink glue flaps until none of them touches a face or another flap"""
        solid = [Polygon(f.p2) for f in self.faces]; done = []
        for t in self.tabs:
            for h, slope in ((t["h"], t["slope"]), (t["h"], 1), (t["h"] * .8, 1), (t["h"] * .6, 1.2), (t["h"] * .45, 1.4), (1.2, 2)):
                poly = Polygon(self.tabpoly(t, h, t["ins"], slope))
                if poly.is_valid and all(poly.intersection(s).area < .02 for s in solid + done): break
            else: raise AssertionError((self.name, "flap does not fit", t))
            t["poly"] = poly; done.append(poly)
        for i, a in enumerate(solid):
            for b in solid[i + 1:]: assert a.intersection(b).area < .05, (self.name, "faces overlap")
        u = unary_union([s.buffer(.01, join_style=2) for s in solid + done])
        assert u.geom_type == "Polygon", (self.name, u.geom_type)
        self.shape = u; return self


def strip(name, A, B, comp, inside, closed=True, rear="", front="", side="", bottom="", h=4.5, hf=None):
    """Unroll the skin between two matching outlines A (front) and B (back)."""
    A, B = [np.array(a, float) for a in A], [np.array(b, float) for b in B]
    if closed: A, B = A + A[:1], B + B[:1]
    s = 0
    for i in range(len(A) - 1):
        f = dedupe([A[i], A[i + 1], B[i + 1], B[i]])
        if len(f) > 2: s += np.dot(np.cross(A[i + 1] + B[i + 1] - A[i] - B[i], B[i] + B[i + 1] - A[i] - A[i + 1]), np.mean(f, axis=0) - V(*inside))
    if s < 0: A, B = A[::-1], B[::-1]
    pc = Piece(name, comp); prev = None; p = q = None
    for i in range(len(A) - 1):
        a, a1, b1, b = A[i], A[i + 1], B[i + 1], B[i]
        quad = dedupe([a, a1, b1, b])
        if len(quad) == 4:
            n1 = normal([a, a1, b1]); off = np.dot(n1, b - a)
            if abs(off) < .06: polys, diag = [quad], None
            elif off < 0: polys, diag = [[a, a1, b1], [a, b1, b]], (a, b1)
            else: polys, diag = [[a, a1, b], [a1, b1, b]], (a1, b)
        else: polys, diag = [quad], None
        # lay the polygon that owns edge b->a first
        polys.sort(key=lambda P: not (any(x is a for x in P) and any(x is b for x in P)) and len(quad) == 4)
        if prev is None: q0 = (0., 0.); p0 = (0., float(np.linalg.norm(b - a)))
        else: p0, q0 = q, p                         # b, a in flat coordinates
        f = pc.add(polys[0], b, a, p0, q0); pos = {id(r): t for r, t in zip(f.p3, f.p2)}
        flat = {}
        def note(P3, fc):
            for r, t in zip(P3, fc.p2): flat[tuple(np.round(r, 6))] = t
        note(polys[0], f); fs = [f]
        if prev is not None: pc.crease(prev, f, p0, q0)
        if len(polys) == 2:
            e = polys[1]; m = len(e)
            for k in range(m):
                r0, r1 = e[k], e[(k + 1) % m]
                if tuple(np.round(r0, 6)) in flat and tuple(np.round(r1, 6)) in flat:
                    g = pc.add(e, r0, r1, flat[tuple(np.round(r0, 6))], flat[tuple(np.round(r1, 6))]); break
            pc.crease(f, g, flat[tuple(np.round(r0, 6))], flat[tuple(np.round(r1, 6))]); note(e, g); fs.append(g)
        F = lambda r: flat[tuple(np.round(r, 6))]
        if i == 0 and bottom: pc.tab(F(b), F(a), h, bottom)
        if rear: pc.tab(F(b1), F(b), h, rear)
        if front: pc.tab(F(a), F(a1), hf or h, front)
        p, q = F(a1), F(b1)
        prev = next(x for x in reversed(fs) if any(np.allclose(r, a1) for r in x.p3) and any(np.allclose(r, b1) for r in x.p3))
    if closed or (side and not bottom): pc.tab(p, q, 5, side)
    elif bottom: pc.tab(p, q, h, bottom)
    return pc


# ---- markings: shapes drawn in a top, bottom or side view, projected on faces ----
AX = dict(top=(0, 1, 2, 1), bot=(0, 1, 2, -1), side=(0, 2, 1, 0), right=(0, 2, 1, 1), left=(0, 2, 1, -1), front=(1, 2, 0, -1), back=(1, 2, 0, 1))

def _parts(g):
    if g.is_empty: return []
    return list(g.geoms) if hasattr(g, "geoms") else [g]

def mark(face, view, pts, **k):
    """like _mark, and remembers the layer, so that all faces of a part are painted layer by layer"""
    n = len(face.art); face.layer += 1; _mark(face, view, pts, **k)
    for a in face.art[n:]: face.layers[id(a)] = face.layer

def _mark(face, view, pts, fill=None, stroke=INK, w=.15, closed=True):
    i, j, k, sgn = AX[view]
    if (sgn and face.n[k] * sgn < .12) or (not sgn and abs(face.n[k]) < .25): return
    M = np.array([[face.U[i], face.V[i]], [face.U[j], face.V[j]]]); o = np.array([face.O[i], face.O[j]])
    if abs(np.linalg.det(M)) < .05: return
    I = np.linalg.inv(M); s = -I @ o
    g = (Polygon(pts) if closed else LineString(pts))
    g = affinity.affine_transform(g, [I[0, 0], I[0, 1], I[1, 0], I[1, 1], s[0], s[1]])
    for r in _parts(g.intersection(Polygon(face.p2))):
        if fill and r.geom_type == "Polygon" and r.area > .02:
            face.art.append((list(r.exterior.coords), fill, None, 0, True))
        elif r.geom_type == "LineString" and r.length > .1 and stroke:
            face.art.append((list(r.coords), None, stroke, w, False))
    if closed and (stroke or fill):              # "BW": outline for the colour-in version only
        for r in _parts(g.exterior.intersection(Polygon(face.p2).buffer(-.02))):
            if r.geom_type == "LineString": face.art.append((list(r.coords), None, stroke or "BW", w, False))


# ---- 3D pictures with real hidden-surface removal ------------------------------
def render(items, az, el, width, pad=4, px=9, colour=True, paper="#FFFFFF"):
    """items: (piece, transform, faded). Returns (PIL image, width mm, height mm) before scaling."""
    a, e = math.radians(az), math.radians(el)
    c = V(-math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
    r = unit(np.cross(V(0, 0, 1), c)); up = np.cross(c, r); L = unit(V(-.45, .25, .85))
    P = [(pc, f, [tf(p) for p in f.p3], fade) for pc, tf, fade in items for f in pc.faces]
    S = np.array([(np.dot(p, r), np.dot(p, up)) for _, _, q, _ in P for p in q])
    x0, y0 = S.min(0) - pad; x1, y1 = S.max(0) + pad
    k = width * px / (x1 - x0); W, H = int(width * px), int((y1 - y0) * k)
    img = np.ones((H, W, 3)) * np.array(rgb(paper)); Z = np.full((H, W), -1e9)
    for pc, f, q, fade in P:
        g = Face(q, f.p2, f.comp); facing = float(np.dot(g.n, c))
        if abs(facing) < 1e-3: continue
        def scr(t):
            p = g.O + g.U * t[0] + g.V * t[1]; return ((np.dot(p, r) - x0) * k, (y1 - np.dot(p, up)) * k)
        sp = [scr(t) for t in f.p2]; dep = [np.dot(p, c) for p in q]
        A = np.array([(s[0], s[1], 1) for s in sp]); co = np.linalg.lstsq(A, np.array(dep), rcond=None)[0]
        if facing < 0: co[2] -= .06          # the printed side wins where two skins touch
        bx0, by0 = max(0, int(min(s[0] for s in sp)) - 3), max(0, int(min(s[1] for s in sp)) - 3)
        bx1, by1 = min(W, int(max(s[0] for s in sp)) + 4), min(H, int(max(s[1] for s in sp)) + 4)
        yy, xx = np.mgrid[by0:by1, bx0:bx1]; D = co[0] * xx + co[1] * yy + co[2]
        sh = .7 + .3 * max(0, float(np.dot(g.n if facing > 0 else -g.n, L)))
        def paint(pts, col, line, eps, write=False):
            m = Image.new("L", (bx1 - bx0, by1 - by0)); d = ImageDraw.Draw(m); t = [(s[0] - bx0, s[1] - by0) for s in pts]
            if line: d.line(t, fill=255, width=max(1, round(line * k)))
            elif len(t) > 2: d.polygon(t, fill=255)
            ok = (np.array(m) > 0) & (D > Z[by0:by1, bx0:bx1] - eps)
            img[by0:by1, bx0:bx1][ok] = col
            if write: Z[by0:by1, bx0:bx1][ok] = D[ok]
        def tone(h):
            v = np.array(rgb(h))
            if not colour: v = np.ones(3)
            if fade: v = v * .12 + .85
            return np.clip(v * (sh if colour else .93 + .07 * sh), 0, 1)
        base = f.fill if facing > 0 else "#E8E6E0"
        paint(sp, tone(base), 0, 0, True)
        if facing > 0:
            for pts, fill, stroke, w, _ in f.art:
                if fill: paint([scr(t) for t in pts], tone(fill), 0, .02)
                elif not fade and not (colour and stroke == "BW"): paint([scr(t) for t in pts], np.array(rgb(stroke)) if colour else V(.45, .45, .45), max(w, .22), .05)
        lc = V(.62, .64, .66) if fade else np.array(rgb(INK))
        for i in range(len(sp)):
            t0, t1 = f.p2[i - 1], f.p2[i]
            if any(min(math.dist(t0, a_) + math.dist(t1, b_), math.dist(t0, b_) + math.dist(t1, a_)) < .01 for a_, b_ in f.soft): continue
            paint([sp[i - 1], sp[i]], lc, .3, .4)
    im = Image.fromarray((img * 255).astype("uint8"))
    return im.resize((W * 2 // 3, H * 2 // 3), Image.LANCZOS), width, width * H / W


def place_image(c, im, x, y, w, h):
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0)
    c.drawImage(ImageReader(b), x * mm, y * mm, w * mm, h * mm)


# ---- packing and printing -----------------------------------------------------
PW, PH = 297, 210
CELL = 1.                                       # grid of the overlap test in mm; 2 is about 5 times faster
_opts = {}
def _grid(): return int(283 / CELL), int(190 / CELL), (int(384 / CELL), int(576 / CELL))
def _options(pc, label_h, gap, angles):
    """all turned versions of a part with its label, as 1 mm pictures ready for a fast overlap test"""
    k = (id(pc), label_h, gap, tuple(angles)); GX, GY, N = _grid()
    if k in _opts: return _opts[k]
    out = []
    for a in angles:
        s = affinity.rotate(pc.shape, a, origin=(0, 0)); x0, y0, x1, y1 = s.bounds; lw = len(pc.label) * 1.22 + 2
        # label right under the part, where the lower edge leaves most room
        ly, X = max((s.intersection(box(X, y0 - 1, X + lw, y1 + 1)).bounds[1], -X) for X in np.arange(x0, max(x1 - lw, x0 + .1), 6))
        lab = box(-X, ly - label_h, lw - X, ly - .3); hull = unary_union([s, lab]).buffer(gap / 2, join_style=2)
        x0, y0, x1, y1 = hull.bounds; W, H = math.ceil((x1 - x0) / CELL) + 1, math.ceil((y1 - y0) / CELL) + 1
        if x1 - x0 > 283 or y1 - y0 > 190: continue
        im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
        for g in _parts(hull.buffer(.5 * CELL)): d.polygon([((x - x0) / CELL, (y - y0) / CELL) for x, y in g.exterior.coords], fill=1, outline=1)
        for g in _parts(hull.buffer(.5 * CELL)):                 # small parts may lie in the windows of big ones
            for r in g.interiors:
                if Polygon(r).area > 100: d.polygon([((x - x0) / CELL, (y - y0) / CELL) for x, y in r.coords], fill=0, outline=1)
        m = np.array(im, float); out.append((a, lab, hull, m, np.conj(np.fft.rfft2(m, N))))
    _opts[k] = out; return out

def pack(pieces, label_h=4.2, gap=2.2, angles=range(0, 360, 15), cell=None):
    """first page and position with room; every page keeps a 7 mm margin and a title line"""
    safe = box(7, 7, PW - 7, PH - 13); global CELL
    if cell: CELL = cell
    pages, occ = [], []; GX, GY, N = _grid()
    for pc in pieces:
        for n in range(len(pages) + 1):
            if n == len(pages): pages.append([]); occ.append(np.zeros((GY, GX)))
            if occ[n].sum() + pc.shape.area / CELL**2 > GX * GY: continue
            F = np.fft.rfft2(occ[n], N); best = None
            for a, lab, hull, m, G in _options(pc, label_h, gap, angles):
                x0, y0, x1, y1 = hull.bounds; nx, ny = int((283 - (x1 - x0)) / CELL) + 1, int((190 - (y1 - y0)) / CELL) + 1
                free = np.fft.irfft2(F * G, N)[:ny, :nx] < .5
                X = np.flatnonzero(free.any(0))
                if not len(X): continue
                X = X[0]; Y = np.flatnonzero(free[:, X])[-1]; sc = X * CELL + (x1 - x0) * .5
                if best is None or sc < best[0]: best = (sc, a, 7 + X * CELL - x0, 7 + Y * CELL - y0, lab, X, Y, m, hull)
            if best:
                _, a, dx, dy, lab, X, Y, m, hull = best; q = occ[n][Y:Y + m.shape[0], X:X + m.shape[1]]; q[:] = np.maximum(q, m[:q.shape[0], :q.shape[1]])
                pages[n].append((pc, a, dx, dy, lab, affinity.translate(hull, dx, dy))); break
            if not pages[n]: raise AssertionError((pc.name, "too big for A4", pc.shape.bounds))
    for i, pg in enumerate(pages):
        sh = [(pc, affinity.translate(affinity.rotate(pc.shape, a, origin=(0, 0)), dx, dy)) for pc, a, dx, dy, *_ in pg]
        for j, (pc, s) in enumerate(sh):
            assert safe.buffer(.01).contains(s), (pc.name, "outside printable area")
            for qc, t in sh[j + 1:]: assert s.distance(t) > 1.5, (pc.name, qc.name)
            for k, (qc, *_, lab, h) in enumerate(pg):
                if k != j: assert not affinity.translate(lab, pg[k][2], pg[k][3]).intersects(s), (qc.name, "label covered by", pc.name)
    return pages


def draw_piece(c, pc, colour):
    def path(pts, close=True):
        p = c.beginPath(); p.moveTo(pts[0][0] * mm, pts[0][1] * mm)
        for x, y in pts[1:]: p.lineTo(x * mm, y * mm)
        if close: p.close()
        return p
    for t in pc.tabs:
        c.setFillGray(.93); c.drawPath(path(list(t["poly"].exterior.coords)), stroke=0, fill=1)
    for f in pc.faces:
        c.setFillColorRGB(*(rgb(f.fill) if colour else (1, 1, 1)))
        c.setStrokeColorRGB(*(rgb(f.fill) if colour else (1, 1, 1))); c.setLineWidth(.05 * mm)
        c.drawPath(path(f.p2), stroke=1, fill=1)
    if pc.faces:
        for pts, fill, stroke, w, closed in [a for _, a in sorted(((g.layers.get(id(a), 0), a) for g in pc.faces for a in g.art), key=lambda t: t[0])]:
            if fill:
                c.setFillColorRGB(*(rgb(fill) if colour else (1, 1, 1))); c.setStrokeColorRGB(*rgb(fill)); c.setLineWidth(.08 * mm); c.drawPath(path(pts), stroke=int(colour), fill=1)
            elif not (colour and stroke == "BW"):
                c.setStrokeColorRGB(*(rgb(stroke) if colour or stroke == '#000000' else (.45, .45, .45))); c.setLineWidth(w * mm); c.drawPath(path(pts, False), stroke=1, fill=0)
    def seg(p, q, w, dash=None, g=0):
        c.saveState(); c.setLineCap(0); c.setStrokeGray(g); c.setLineWidth(w * mm)
        if dash: c.setDash([d * mm for d in dash])
        c.line(p[0] * mm, p[1] * mm, q[0] * mm, q[1] * mm); c.restoreState()
    for p, q in pc.folds: seg(p, q, .4, None, 1); seg(p, q, .2, (1.5, 1))
    for p, q in pc.valleys: seg(p, q, .55, None, 1); seg(p, q, .4, (.4, .9))
    for t in pc.tabs:
        if t["text"] and t["poly"].area > 14:
            m = t["poly"].centroid; ang = math.degrees(math.atan2(t["q"][1] - t["p"][1], t["q"][0] - t["p"][0]))
            c.saveState(); c.translate(m.x * mm, m.y * mm); c.rotate(ang); c.setFillGray(.35); c.setFont("Helvetica", 5.5)
            c.drawCentredString(0, -.7 * mm, t["text"]); c.restoreState()
    for x, y, d in pc.holes:
        c.setStrokeGray(0); c.setFillGray(1); c.setLineWidth(.2 * mm); c.circle(x * mm, y * mm, d / 2 * mm, stroke=1, fill=1)
        seg((x - d, y), (x + d, y), .12); seg((x, y - d), (x, y + d), .12)
    for x, y, s, size, rot, *g in pc.marks:
        c.saveState(); c.translate(x * mm, y * mm); c.rotate(rot); c.setFillGray(g[0] if g and colour else .25); c.setFont("Helvetica", size); c.drawCentredString(0, 0, s); c.restoreState()
    for q in pc.cuts:
        c.setStrokeGray(0); c.setFillGray(1); c.setLineWidth(.28 * mm); c.drawPath(path(q), stroke=1, fill=1)
    for p, q in pc.lines: seg(p, q, .3)
    c.setStrokeGray(0); c.setLineWidth(.28 * mm); c.setLineJoin(1); c.drawPath(path(list(pc.shape.exterior.coords)), stroke=1, fill=0)


# ---- guide helpers and PDF output ----------------------------------------------
def wrap(c, s, font, size, width):
    out, line = [], ""
    for w in s.split():
        if c.stringWidth(line + w, font, size) / mm > width: out.append(line); line = ""
        line += w + " "
    return out + [line]

def text(c, x, y, s, size=9, font="Helvetica", col="#22282D", align="l"):
    c.setFillColorRGB(*rgb(col)); c.setFont(font, size)
    (c.drawString if align == "l" else c.drawCentredString if align == "c" else c.drawRightString)(x*mm, y*mm, s)

def para(c, x, y, s, width, size=9, lead=4.5, **k):
    for l in wrap(c, s, "Helvetica", size, width): text(c, x, y, l, size, **k); y -= lead
    return y

def picture(c, its, view, x, y, w, h, colour, px=10):
    im, a, b = render(its, *view, w, colour=colour, px=px); k = min(w/a, h/b)
    place_image(c, im, x + (w-a*k)/2, y + (h-b*k)/2, a*k, b*k)

def legend(c, x, y, extra=()):
    c.setStrokeGray(0); c.setLineWidth(.28*mm); c.line(x*mm, (y+1)*mm, (x+14)*mm, (y+1)*mm); text(c, x+17, y, "cut")
    c.saveState(); c.setLineWidth(.2*mm); c.setDash([1.5*mm, 1*mm]); c.line(x*mm, (y-5)*mm, (x+14)*mm, (y-5)*mm)
    c.setLineWidth(.4*mm); c.setDash([.4*mm, .9*mm]); c.line(x*mm, (y-11)*mm, (x+14)*mm, (y-11)*mm); c.restoreState()
    text(c, x+17, y-6, "fold back"); text(c, x+17, y-12, "fold forward")
    c.setFillGray(.9); c.rect((x+44)*mm, (y-1)*mm, 10*mm, 5*mm, stroke=0, fill=1); text(c, x+57, y, "glue flap")

def step_box(c, x, y, w, h, n, title, words, its, view, colour, acc):
    c.setStrokeGray(.75); c.setLineWidth(.2*mm); c.roundRect(x*mm, y*mm, w*mm, h*mm, 2*mm)
    text(c, x+4, y+h-8, f"{n}  {title}", 13, "Helvetica-Bold", acc)
    b = para(c, x+4, y+h-13, words, w-9, 8.2, 3.9)
    if its: picture(c, its, view, x+8, y+2, w-16, b+1-y, colour, 10)

def parts_page(c, title, name, n, total, pg, colour):
    text(c, 8, PH-8.5, f"{title}   {n}/{total}   {name}", 10, "Helvetica-Bold")
    c.setStrokeGray(0); c.setLineWidth(.3*mm); c.line((PW-60)*mm, (PH-7)*mm, (PW-10)*mm, (PH-7)*mm)
    for q in (PW-60, PW-10): c.line(q*mm, (PH-8.3)*mm, q*mm, (PH-5.7)*mm)
    text(c, PW-62, PH-8, "This line must be 5 cm:", 7, align="r")
    for pc, a, dx, dy, lab, t in sorted(pg, key=lambda q: not q[0].cuts):   # parts with windows first: small parts may lie in them
        c.saveState(); c.translate(dx*mm, dy*mm); c.saveState(); c.rotate(a); draw_piece(c, pc, colour); c.restoreState()
        text(c, lab.bounds[0]+.5, lab.bounds[1]+.8, pc.label, 6.5, "Helvetica-Bold"); c.restoreState()
    c.showPage()

def cover(pdf, here):
    """small picture of the first page for the README; the big page images are not kept in git"""
    import pymupdf
    pymupdf.open(pdf)[0].get_pixmap(dpi=80).save(here / "cover.png")

def export_png(pdf, folder):
    import pymupdf
    if folder.name == "png-coloured": cover(pdf, folder.parent)
    folder.mkdir(exist_ok=True)
    for o in folder.glob("*.png"): o.unlink()
    for i, g in enumerate(pymupdf.open(pdf), 1):
        q = g.get_pixmap(dpi=300); q.set_dpi(300, 300); q.save(folder / f"page-{i:02d}.png")
