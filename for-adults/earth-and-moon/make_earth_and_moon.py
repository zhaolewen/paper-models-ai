# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""The Earth and the Moon at the same scale, 1:103 million, of 120 g paper. Run: uv run make_earth_and_moon.py
Mm, z up. The Sun is far away in the direction of +x. The Earth is built upright and tilted by its joint. Coastlines in land.json: Natural Earth, public domain."""
import sys, json, random
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *
from shapely import segmentize

SEA, ICE, LAND, WOOD, SAND, TUNDRA, COAST = "#3B86C4", "#F4F8FA", "#7DB262", "#4E8F4C", "#E3C67F", "#B4BE95", "#2C4A3A"
NIGHT, GOLD, STEEL, GREY1, GREY2, GREY3, WHITE = "#1E2A4A", "#F2C230", "#8E98A3", "#CFCFCB", "#8F9194", "#B7B7B4", "#FFFFFF"
RE, RM, TILT = 62., 16.9, 23.4                            # radius of the Earth and the Moon, tilt of the axis
Z, ORB = 99., 98.                                         # height of both centres, distance of the Moon
BI, BO, BW = 65., 72., 9.                                 # bracket: inner and outer radius, half its width
RB, HB = 84., 14.                                         # base
D, H, D2, H2 = 8.4, 9., 10., 10.6                         # tubes and holes: axle, and sleeve round the axle
rad = math.radians
arc = lambda r, a0, a1, n: [(r*math.cos(rad(a0+(a1-a0)*i/n)), r*math.sin(rad(a0+(a1-a0)*i/n))) for i in range(n+1)]

# ---- maps: (shape in degrees, colour, outline) ----------------------------------
def earth_map():
    J = json.loads((HERE/"land.json").read_text()); U = lambda k: unary_union([Polygon(p[0], p[1:]).buffer(0) for p in J[k]]); land, ice = U("land"), U("ice"); wave = lambda x, y: (x+1.2*math.sin(y/3.1+x/9)+.5*math.sin(y/1.3), y+1.3*math.sin(x/6.7)+.8*math.sin(x/2.9+y/5)+.3*math.sin(x/1.1)); soft = lambda p: Polygon([wave(*q) for q in segmentize(Polygon(p).buffer(-2).buffer(4.5).buffer(-2.5), 1).exterior.coords]).buffer(0)
    sand = [[(-17, 16), (-17, 28), (-5, 33), (10, 34), (33, 31), (37, 18), (30, 15), (15, 14), (0, 15)], [(35, 31), (48, 31), (57, 22), (52, 15), (43, 14), (37, 22)], [(50, 45), (75, 47), (80, 43), (66, 30), (60, 25), (54, 30), (52, 37)], [(76, 41), (88, 46), (105, 46), (115, 45), (108, 39), (95, 36), (80, 36)], [(114, -22), (122, -18), (134, -17), (141, -20), (143, -30), (136, -32), (125, -32), (116, -28)], [(12, -17), (20, -19), (26, -23), (24, -29), (17, -32), (13, -25)], [(-120, 41), (-109, 42), (-103, 33), (-102, 25), (-110, 26), (-117, 32)], [(-72, -18), (-67, -20), (-68, -30), (-64, -38), (-65, -50), (-73, -50), (-71, -38), (-72, -30)], [(41, 13), (52, 13), (47, 2), (41, 3)]]
    wood = [[(-79, 2), (-70, 9), (-55, 6), (-47, -2), (-52, -12), (-65, -15), (-77, -10)], [(8, 6), (28, 5), (31, -4), (20, -7), (9, -3)], [(94, 22), (108, 20), (128, 10), (156, -4), (150, -11), (105, -10), (94, 4)], [(-135, 60), (-120, 63), (-95, 58), (-60, 53), (-66, 48), (-90, 48), (-125, 50)], [(28, 64), (60, 63), (100, 67), (135, 65), (138, 52), (100, 52), (60, 56), (30, 57)]]
    G = [LineString([(-180, a), (180, a)]) for a in (-66.6, -23.4, 0, 23.4, 66.6)]+[LineString([(a, -90), (a, 90)]) for a in range(-165, 180, 30)]
    return [(g, None, "#8FBBE0") for g in G]+[(box(-180, 81, 180, 90), "#E3EFF6", None), (land, LAND, None), (land.intersection(soft([(-200, 66), (200, 66), (200, 95), (-200, 95)])), TUNDRA, None)]+[(soft(p).intersection(land), WOOD, None) for p in wood]+[(soft(p).intersection(land), SAND, None) for p in sand]+[(land, None, COAST), (ice, ICE, None), (ice, None, COAST)]
def moon_map():
    r = random.Random(4)
    def blob(la, lo, a, b=None, wob=.09):
        b = b or a; f = [r.uniform(0, 6.3) for _ in range(3)]; q = []
        for i in range(40):
            t = i*math.pi/20; m = 1+wob*(math.sin(2*t+f[0])+.7*math.sin(3*t+f[1])+.5*math.sin(5*t+f[2])); q.append((lo+b*m*math.cos(t)/math.cos(rad(la)), la+a*m*math.sin(t)))
        return Polygon(q).buffer(0)
    seas = unary_union([blob(*p) for p in ((33, -16, 17, 18), (28, 17, 10, 11), (8, 30, 12, 14), (17, 59, 7, 8), (-6, 51, 12, 9), (-15, 35, 5.5), (-20, -16, 10, 12), (-24, -39, 6.5), (16, -55, 26, 13), (-9, -30, 9, 14), (57, 0, 4, 21), (13, 4, 5), (1, 87, 5), (57, 81, 4), (-20, -94, 5), (27, 147, 5), (-20, 129, 3.5), (-34, 163, 6))])
    world = box(-180, -90, 180, 90); out = [(blob(-52, -165, 17, 17).intersection(world), GREY3, None), (seas.intersection(world), GREY2, None), (seas.intersection(world), None, "#6E7073")]
    for la, lo, a in ((-43, -11, 9), (10, -20, 5), (8, -38, 3.5), (24, -47, 3)):              # bright craters with rays
        q = [(lo+a*(1 if i % 2 else .42)*math.cos(i*math.pi/9)/math.cos(rad(la)), la+a*(1 if i % 2 else .42)*math.sin(i*math.pi/9)) for i in range(18)]; out.append((Polygon(q).buffer(0), "#E9E9E5", None))
    spots = []
    while len(spots) < 75:
        la, lo, a = math.degrees(math.asin(r.uniform(-.93, .93))), r.uniform(-172, 172), r.choice((1.8, 2.2, 2.8, 3.8)); c = blob(la, lo, a, wob=0)
        if c.distance(seas) > 1 and all(c.distance(q) > 1.5 for q in spots): spots.append(c)
    return out+[(c, GREY3, None) for c in spots]+[(c, None, "#7D7F82") for c in spots]
def art_on(f, arts, cell, to):
    """draw the part of a map that lies in one cell (degrees) on a face; to: degrees -> flat mm"""
    inner = cell.buffer(-.02)
    for n, (g, fill, line) in enumerate(arts):
        if not g.intersects(cell): continue
        def add(co, *a): e = ([to(*p[:2]) for p in co], *a); f.art.append(e); f.layers[id(e)] = n+1
        if fill:
            for p in _polys(g.intersection(cell)):
                p = segmentize(p, 2); add(p.exterior.coords, fill, None, 0, True)
                for h in p.interiors: add(h.coords, SEA, None, 0, True)
        if line:
            for l in lines(g.boundary.intersection(inner) if g.area else g.intersection(inner)): add(segmentize(l, 2).coords, None, line, .15, False)
        f.layer = n+1
def _polys(g): return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > .01]
def lines(g): return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "LineString" and p.length > .05]

# ---- globes: strips of gores, joined at the equator ---------------------------------
def ball(c, r, arts, fill, l0, l1, top, step=7.5, turn=0, n=0, bend=1, low=None):
    """picture of a globe or a part of it. bend < 1: the n gores (all round) are still open"""
    c = V(*c); pc = Piece("", "x"); w = 360/n if n else 0
    def at(lo, la, mid):
        if bend == 1: return c+r*V(math.cos(rad(la))*math.cos(rad(lo+turn)), math.cos(rad(la))*math.sin(rad(lo+turn)), math.sin(rad(la)))
        a = rad(mid+turn); q = r-r*(1-math.cos(bend*rad(la)))/bend; return c+V(q*math.cos(a), q*math.sin(a), r*math.sin(bend*rad(la))/bend)+V(-math.sin(a), math.cos(a), 0)*r*math.cos(rad(la))*rad(lo-mid)
    low = -top if low is None else low; las = list(np.linspace(low, top, round((top-low)/step)+1)); los = list(np.linspace(l0, l1, round((l1-l0)/step)+1))
    for a, b in zip(los, los[1:]):
        for p, q in zip(las, las[1:]):
            m = l0+(math.floor(((a+b)/2-l0)/w)+.5)*w if n else 0; P = [at(a, p, m), at(b, p, m), at(b, q, m), at(a, q, m)]; f = pc.add(P, P[int(p < -89)], P[1+int(p < -89)]); f.fill = fill; f.soft = list(zip(f.p2, f.p2[1:]+f.p2[:1]))
            def to(x, y): u, v = (x-a)/(b-a), (y-p)/(q-p); return f.flat((P[0]*(1-u)+P[1]*u)*(1-v)+(P[3]*(1-u)+P[2]*u)*v)
            art_on(f, arts, box(a, p, b, q), to)
    return pc
def gores(s, key, name, r, n, l0, count, top, tabs, hmax, slack, arts, colour, group):
    """count gores of a globe of n gores, starting at longitude l0; joined over the equator, with glue flaps on the right-hand edges between the latitudes tabs"""
    w = 2*math.pi*r/n; half = lambda la: w/2*(1 if abs(la) <= 6 else math.cos(rad(la))); y = lambda la: r*rad(la); N = [6+(tabs[0]-6)*i/6 for i in range(6)]+list(tabs)+[top]; L = [-a for a in N[::-1]]+N         # straight between the flaps: at most 0.1 mm off
    G = [Polygon([((i+.5)*w+half(a), y(a)) for a in L]+[((i+.5)*w-half(a), y(a)) for a in L[::-1]]).buffer(.0006, join_style=2) for i in range(count)]
    P = [V(*p, 0) for p in list(unary_union(G).exterior.coords)[:-1]]; P = P if normal(P)[2] > 0 else P[::-1]
    pc = Piece("", "x"); f = pc.add(P, P[0], P[1], tuple(P[0][:2]), tuple(P[1][:2]))
    for i in range(count):
        x = (i+.5)*w; e = lambda a: (x+half(a), y(a)); lo = l0+(i+.5)*360/n
        for a, b in zip(tabs, tabs[1:]):
            h = min(hmax, w*(1-math.cos(rad(a+1)))-slack)
            pc.tab(e(a), e(b), h=h, slope=.3); pc.tab(e(-b), e(-a), h=h, slope=.3)
        art_on(f, arts, box(lo-180/n, -top, lo+180/n, top), lambda a, b: (x+r*math.cos(rad(b))*rad(a-lo), y(b)))
    for t in pc.tabs: t["ins"] = .8
    return s.reg(key, name, pc, colour, group)
def spider(s, key, name, c, r, n, w, l, up, hole, group):
    """disc on the equator with n long flaps that lie behind the seams of the gores"""
    c = V(*c); P = []; E = []
    for i in range(n):
        a = 2*math.pi*i/n; h = math.asin(w/2/r); E.append((c+r*V(math.cos(a-h), math.sin(a-h), 0), c+r*V(math.cos(a+h), math.sin(a+h), 0))); P += E[-1]; b = 2*math.pi/n-2*h; P += [c+r*V(math.cos(a+h+b*k/6), math.sin(a+h+b*k/6), 0) for k in range(1, 6)]
    pc = Piece("", "x"); f = pc.add(P if up else P[::-1]); pc.holes.append((*f.flat(c), hole))
    for p, q in E: pc.edge_tab(f, p, q, h=l, slope=.06, ins=.5)
    s.reg(key, name, pc, WHITE, group); q = Piece("", "x"); q.faces = [f]; s.show[key] = q; g = 1 if up else -1
    for i in range(n):
        a = 2*math.pi*i/n; t = V(-math.sin(a), math.cos(a), 0)*w/2*.93; e = [c+V(r*math.cos(b)*math.cos(a), r*math.cos(b)*math.sin(a), g*r*math.sin(b)) for b in (l/r*k/3 for k in range(4))]
        for u, v in zip(e, e[1:]): z = [u-t, u+t, v+t, v-t]; q.add(z if g > 0 else z[::-1]).fill = "#DCDCDC"
def pole_cap(s, key, name, c, r, top, up, rc, hole, arts, colour, group, turn=0):
    """round cap over the tips of the gores, with the map of the pole"""
    s.cap(key, name, (c[0], c[1], c[2]+up*(r*math.sin(rad(top))+.3)), (0, 0, up), rc, colour, group, hole); f = s.pieces[key].faces[0]; o = Polygon(f.p2); lim = math.degrees(rc/r)+1; cap = box(-180, 90-lim, 180, 90) if up > 0 else box(-180, -90, 180, lim-90)
    to = lambda lo, la: f.flat(V(c[0], c[1], 0)+r*rad(90-abs(la))*V(math.cos(rad(lo+turn)), math.sin(rad(lo+turn)), 0)+V(0, 0, f.p3[0][2]))
    for n, (g, fill, line) in enumerate(arts):
        def add(co, *a): e = (list(co), *a); f.art.append(e); f.layers[id(e)] = n+1
        for p in _polys(g.intersection(cap)) if g.area else []:
            q = Polygon([to(*t) for t in segmentize(p, 1).exterior.coords]).buffer(0)
            if fill:
                for t in _polys(q.intersection(o)): add(t.exterior.coords, fill, None, 0, True)
        if line:
            for l in lines((g.boundary if g.area else g).intersection(cap.intersection(box(-179.98, -89.9, 179.98, 89.9)))):
                for t in lines(LineString([to(*t) for t in segmentize(l, 1).coords]).intersection(o.buffer(-.02))): add(t.coords, None, line, .15, False)
        f.layer = n+1
    b = 90-math.degrees(rc/r); q = (.02 if not hole else math.degrees(hole/2/r)); s.show[key] = ball(c, r+.35, arts, colour, -180, 180, 90-q if up > 0 else -b, 7.5, turn, low=b if up > 0 else q-90)

def soften(pc):
    """bend, don't fold: only the folds of the glue flaps stay"""
    e = {(t["p"], t["q"]) for t in pc.tabs}; gone = [q for q in pc.folds+pc.valleys if q not in e]; pc.folds = [q for q in pc.folds if q in e]; pc.valleys = []
    for f in pc.faces: f.soft += gone
    for t in pc.tabs: t["text"] = ""
    return pc

def build():
    s = Robot(file="earth-and-moon", title="Earth and Moon", sub="Turning globe with a Moon that goes round it, for adults", accent="#24497F", packing=(1.7, 2.), turns=dict(angles=range(0, 360, 90)), order=ORDER)
    s.joints = dict(tilt=("y", 0, Z), orbit=("z", 0, 0)); s.chains = dict(body=[], earth=["tilt"], moon=["orbit"]); B = s.block; E, L = earth_map(), moon_map(); C, M = (0, 0, Z), (ORB, 0, Z)
    # Earth: two strips of six gores on a double disc, with a sleeve that turns round the axle
    for k, l0, w in (("A", -180, "west"), ("B", 0, "east")):
        gores(s, k, f"Earth, {w}", RE, 12, l0, 6, 84, (23, 34, 45, 56, 67, 76), 4.2, .6, E, SEA, "earth"); s.show[k] = ball(C, RE, E, SEA, l0, l0+180, 84)
        s.show[k+"0"] = ball(C, RE, E, SEA, l0, l0+180, 84, n=12, bend=.45); s.group[k+"0"] = "earth"
    for k, u in (("DU", 1), ("DD", -1)): spider(s, k, f"Earth disc, {'upper' if u > 0 else 'lower'}", (0, 0, Z+u*.1), RE-.4, 12, 13, 26, u > 0, H2, "earth")
    s.tube("Y", "Sleeve", (0, 0, Z-61.4), (0, 0, Z+61.4), D2, 78, "earth")
    for k, u, w in (("PN", 1, "North Pole"), ("PS", -1, "South Pole")): pole_cap(s, k, w, C, RE, 84, u, 14.5, H, E, SEA if u > 0 else ICE, "earth")
    s.tube("X", "Axle", (0, 0, Z-BO-.3), (0, 0, Z+BO+.3), D, 80, "earth")
    for k, u, w in (("CN", 1, "north"), ("CS", -1, "south")): s.cap(k, f"Axle cap, {w}", (0, 0, Z+u*(BO+.7)), (0, 0, u), 8.8, STEEL, "earth")
    # bracket round the Earth, from the South Pole under the globe to the North Pole; column
    a0, a1, n = 270-TILT-10, 450-TILT+10, 36; P = lambda r, y: [(x, y, Z+z) for x, z in arc(r, a0, a1, n)]; mid = rad((a0+a1)/2)
    for g, w in ((1, "R"), (-1, "L")):
        q = [V(*p) for p in P(BO, g*BW)+P(BI, g*BW)[::-1]]; q = q if normal(q)[1]*g > 0 else q[::-1]; pc = Piece("", "x"); pc.add(q, q[0], q[n]); s.reg("Q"+w, f"Bracket side, {'right' if g > 0 else 'left'}", pc, STEEL, "body")
    def holes(pc, r, *deg):
        for d in deg:
            p = V(r*math.cos(rad(d)), 0, Z+r*math.sin(rad(d))); f = min(pc.faces, key=lambda f: np.linalg.norm(np.mean(f.p3, axis=0)-p)); pc.holes.append((*f.flat(p), H))
    pc = strip("", P(BO, -BW+.15), P(BO, BW-.15), "x", C, closed=False, rear="x", front="x", h=4.2); holes(pc, BO, 270-TILT, 270, 450-TILT); s.reg("QO", "Bracket, outside", soften(pc), STEEL, "body")
    e = lambda y: [P(BO, y)[0]]+P(BI, y)+[P(BO, y)[-1]]; pc = strip("", e(-BW+.15), e(BW-.15), "x", (1000*math.cos(mid), 0, Z+1000*math.sin(mid)), closed=False, rear="x", front="x", bottom="x", h=4.2)
    ends = [f for f in pc.folds+pc.valleys if any(min(math.dist(f[0], p)+math.dist(f[1], q), math.dist(f[1], p)+math.dist(f[0], q)) < .01 for i in (0, -1) for p, q in zip(pc.faces[i].p2, pc.faces[i].p2[1:]+pc.faces[i].p2[:1]))]
    holes(pc, BI, 270-TILT, 270, 450-TILT); soften(pc); pc.folds += [f for f in ends if f not in pc.folds]
    s.reg("QI", "Bracket, inside", pc, STEEL, "body"); s.tube("V", "Column", (0, 0, -.2), (0, 0, Z-BI+.2), D, 80, "body")
    # base with the phases of the Moon
    r = random.Random(7); stars = []
    while len(stars) < 60:
        a, q = r.uniform(0, 6.3), r.uniform(14, 52)
        if not (abs(a) < .45 or a > 5.85) or q < 30: stars.append(fl("top", disc(q*math.cos(a), q*math.sin(a), r.choice((.35, .5, .7)), 8), WHITE))
    art = stars
    for i in range(8):
        a = i*math.pi/4; t = i*45; o = V(math.cos(a), math.sin(a)); u, v = -o, V(-o[1], o[0]); c = o*67; at = lambda p: tuple(c+v*p[0]+u*p[1])      # read from the rim: up is inwards, right is v
        art.append(fl("top", [at(p) for p in disc(0, 0, 5.6, 40)], "#46506E"))
        if i:
            k = 1 if t <= 180 else -1; lim = [(k*5.6*math.sin(b), 5.6*math.cos(b)) for b in np.linspace(0, math.pi, 25)]; ter = [(k*5.6*math.cos(rad(t))*math.sin(b), 5.6*math.cos(b)) for b in np.linspace(math.pi, 0, 25)]
            art.append(fl("top", [at(p) for p in lim+ter[1:-1]], "#F6F1DC"))
    sun = disc(34, 0, 4.6, 30); art += [fl("top", sun, GOLD)]+[ln("top", *[(34+q*math.cos(b), q*math.sin(b)) for q in (5.6, 7.4)], w=.7, c=GOLD) for b in np.arange(12)*math.pi/6]
    art += [ln("top", *[(q*math.cos(rad(d*360/29.53)), q*math.sin(rad(d*360/29.53))) for q in (81.3, RB-.1)], w=.3, c=WHITE) for d in range(30)]
    ring = lambda z, up, m=96: (lambda q: q if up else q[::-1])([(RB*math.cos(2*math.pi*i/m), RB*math.sin(2*math.pi*i/m), z) for i in range(m)])
    for k, z, w, a in (("G", HB, "Base, top", art), ("N", 0, "Base, bottom", ())):
        pc = Piece("", "x"); f = pc.add(ring(z, z > 0)); pc.holes.append((*f.flat(V(0, 0, z)), H)); s.reg(k, w, pc, NIGHT, "body", a); f.soft = []
    f = s.pieces["G"].faces[0]
    def say(t, a, q, size): x, y = f.flat(V(q*math.cos(a), q*math.sin(a), HB)); d = f.flat(V(q*math.cos(a)-math.sin(a), q*math.sin(a)+math.cos(a), HB)); s.pieces["G"].marks.append((x, y, t, size, math.degrees(math.atan2(d[1]-y, d[0]-x)), 1.))
    for i, t in enumerate(("New Moon", "Waxing crescent", "First quarter", "Waxing gibbous", "Full Moon", "Waning gibbous", "Last quarter", "Waning crescent")): say(t, i*math.pi/4, 57.5, 7)
    for d in range(30): say(str(d), rad(d*360/29.53), 79.6, 5.5)
    say("to the Sun", 0, 45, 6)
    for i in (1, 2, 3):
        A = [[(RB-.2)*math.cos(rad(b)), (RB-.2)*math.sin(rad(b))] for b in np.linspace(120*i-60, 120*i+60, 33)]; pc = strip("", [(*p, .15) for p in A], [(*p, HB-.15) for p in A], "x", (0, 0, HB/2), closed=False, rear="x", front="x", side="x", h=4)
        s.reg(f"R{i}", f"Base rim {i}", soften(pc), NIGHT, "body")
        for f in pc.faces[::2]: c = [f.flat(p) for p in f.p3]; q = V(*np.mean(c, axis=0))+V(r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6)); e = (disc(*q, r.choice((.4, .6, .8)), 8), WHITE, None, 0, True); f.art.append(e)
    B("K", "Base core", (boxsec(-18, 18, -18, 18, .2), boxsec(-18, 18, -18, 18, HB-.2)), NIGHT, "body", [], [((0, 0, z), H) for z in (.2, HB-.2)])
    # arm with a window, mast
    z0, z1 = HB+.3, HB+7.3; win = R(61, -6, 82, 6); B("J", "Moon arm", (boxsec(-11, 108.5, -9, 9, z0), boxsec(-11, 108.5, -9, 9, z1)), GOLD, "moon", [], [((x, 0, z), H) for x in (0, ORB) for z in (z0, z1)], h=4)
    for f in s.pieces["J"].faces:
        if abs(f.n[2]) > .9: s.pieces["J"].cuts.append([f.flat(V(x, y, f.p3[0][2])) for x, y in win])
    q = Piece("", "x"); inner = []
    for z in (z0, z1):
        for x0, y0, x1, y1 in ((-11, -9, 61, 9), (82, -9, 108.5, 9), (61, -9, 82, -6), (61, 6, 82, 9)):
            p = [V(*t) for t in boxsec(x0, x1, y0, y1, z)]; f = q.add(p if z == z1 else p[::-1]); f.fill = GOLD
            for a, b in zip(f.p3, f.p3[1:]+f.p3[:1]):
                if a[0] == b[0] and a[0] in (61, 82): f.soft.append((f.flat(a), f.flat(b)))
    for f in s.pieces["J"].faces:
        if abs(f.n[2]) < .5: g = q.add(f.p3); g.fill = GOLD
    s.show["J"] = q
    s.tube("T", "Mast", (ORB, 0, z0-.2), (ORB, 0, Z+.4), D, 80, "moon"); s.cap("CM", "Mast cap", (ORB, 0, z0-.7), (0, 0, -1), 8.8, STEEL, "moon")
    # Moon: one strip of eight gores on a double disc; longitude 0, the near side, faces the Earth
    gores(s, "M", "Moon", RM, 8, -180, 8, 72, (33, 46, 59, 70), 2.8, .5, L, GREY1, "moon"); s.show["M"] = ball(M, RM, L, GREY1, -180, 180, 72, 9, turn=180); s.show["M0"] = ball(M, RM, L, GREY1, -180, 180, 72, 9, turn=180, n=8, bend=.45); s.group["M0"] = "moon"
    for k, u in (("MU", 1), ("MD", -1)): spider(s, k, f"Moon disc, {'upper' if u > 0 else 'lower'}", (ORB, 0, Z+u*.1), RM-.4, 8, 7, 10, u > 0, H, "moon")
    for k, u, h, w in (("MN", 1, 0, "Moon, north"), ("MS", -1, H, "Moon, south")): pole_cap(s, k, w, M, RM, 72, u, 8.2, h, L, GREY1, "moon", turn=180)
    s.colour.update({k: WHITE for k in ("DU", "DD", "MU", "MD")}); return s
ORDER = "QO QI J X T A Y B R1 R2 R3 G QR N QL DU K DD M MU MD V PN PS CN CS CM MN MS".split()
POSE = dict(tilt=TILT, orbit=125)

def words(s):
    I = s.items; ev = [k for k in s.pieces if k not in ("DU", "DD", "MU", "MD", "K", "Y")]; earth = ["A", "B", "PN", "PS"]; br = ["QR", "QL", "QO", "QI"]; base = ["G", "N", "R1", "R2", "R3"]; moon = ["M", "MN", "MS"]; up = lambda k, z: {k: (0, 0, z)}
    s.cover = [(I(ev, pose=POSE), (70, 16), (112, 30, 176, 158))]
    s.intro = lambda n, p, colour: [("Size", ["17 cm tall, on a base of 17 cm. The Earth is 12.4 cm across, the Moon 3.4 cm.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["The Earth turns on its axis, which leans over by 23.4 degrees. The Moon goes round the Earth and always shows it the same side. The window in its arm shows the phase of the Moon and the day."]),
        ("True to scale", ["The Earth and the Moon have the same scale, 1:103 million. Only the distance is too small: the Moon should be 3.7 m away!"]),
        ("You need", ["Paper: A4 printing paper, 120 g, for all pages.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all holes and windows while the part is still flat."])]
    s.names = [("A B P", "Earth, caps of the poles"), ("DU DD Y", "discs and sleeve in the Earth"), ("X V T", "axle, column, mast"), ("Q", "bracket"), ("G N R K", "base"), ("J", "arm of the Moon"), ("M", "Moon with its discs and caps"), ("C", "round caps")]
    s.steps = [
    ("Inside the Earth", ["DU", "DD", "X", "Y"], I(["DU", "DD", "Y0"], move={"DU": (0, 0, 7), "DD": (0, 0, -7)}), (35, 22), "Roll the axle X round a pencil, printed side out, and glue the last turn. Roll the sleeve Y loosely round X, glue its last turn and pull X out: X must turn easily in Y. Glue the discs DU and DD back to back, flap on flap. Push Y through, exactly to the middle, and glue it there. Fold the long flaps up and down."),
    ("Strips round the disc", ["A", "B"], I(["A0", "B0", "DU", "DD", "Y0"], move={"A0": (0, -34, 0), "B0": (0, 34, 0)}), (0, 16), "The gores are the pointed segments of A and B. Cut between them up to 6 mm from the equator. Pull each one over the edge of a table to make it round. Glue A and B round the disc, with the equator on its edge. Every seam lies on the middle of a long flap; the two strips meet on a flap as well. Let it dry."),
    ("Close the Earth", ["PN", "PS"], I(["A", "B", "PN", "PS"], move={**up("PN", 16), **up("PS", -16)}), (70, 20), "Close the north first: glue each small flap behind the next gore, one gore after the other. Fold the flaps of the sleeve open over the tips and glue them. Do the south in the same way. Glue the caps PN and PS on top. Turn PN until the coast of Greenland fits."),
    ("Bracket and column", br+["V"], I(["QR", "QL", "QO", "QI", "V0"], move={"QR": (0, 22, 0), "QL": (0, -22, 0), **up("V0", -45)}), (30, 14), "Bend the strips QI and QO, don't fold them. Glue QI between the sides QR and QL, along the inner edge. Its ends close the ends of the bracket. Roll the column V. Push it through the lowest hole of QI from below, fold its flaps open on the inside and glue them. Slide QO over V and glue it on."),
    ("Base", base+["K", "J"], I(["G", "K", "R1", "R2", "R3", "N"], move={**up("G", 34), **up("K", 12), **up("N", -16)}), (20, 28), "Glue the rims R1, R2 and R3 to a ring round the top G, with their flaps inside. Glue the core K under G, hole on hole. Glue the bottom N on. Glue the arm J as a closed box, with its windows open."),
    ("Moon on its mast", ["MU", "MD", "M", "T", "J", "CM"], I(["MU", "MD", "M0", "T0", "J", "CM"], move={"M0": (0, 0, 42), "CM": (0, 0, -12)}), (40, 14), "Roll the mast T. Glue MU and MD back to back, push T through, fold its flaps open on MU and glue them. Slide the cap MS over T from below. Push T through the end of the arm, fold its flaps open under the arm, glue them and add the cap CM."),
    ("Close the Moon", ["M", "MN", "MS"], I(["M", "MN", "MS"], ["T", "J"], {**up("MN", 10), **up("MS", -10)}), (-20, 10), "Pull the gores of M round and glue them on the disc, like the Earth. The large dark seas must look back along the arm, to the Earth. Close the south, then the north. Glue the caps MS and MN over the tips."),
    ("Arm and bracket", [], I(["J", "T", "M", "MN", "MS", "CM"]+br+["V"], base, {**{k: (0, 0, 34) for k in br+["V"]}, **{k: (0, 0, 12) for k in ("J", "T", "M", "MN", "MS", "CM")}}, dict(orbit=125)), (70, 16), "Push the column V through the arm J and the base. The high end of the bracket points to the Sun on the base. Leave 5 mm between arm and bracket. Fold the flaps of V open under the base and glue them. No glue on the arm: it must turn freely."),
    ("Earth in the bracket", ["X", "CN", "CS"], I(earth+["X0", "CN", "CS"], br+base+["V"], {"X0": (26, 0, 60), "CN": (36, 0, 83)}, dict(tilt=TILT)), (70, 14), "Hold the Earth in the bracket, with the North Pole at the high end. Push the axle X through the bracket, the Earth and the bracket. Fold its flaps open on the outside and glue them. Glue the caps CN and CS on. No glue on the Earth: it must spin."),
    ("How it works", [], I(ev, pose=dict(tilt=TILT, orbit=90)), (75, 42), "The Sun shines from the side of the New Moon. Turn the Earth once, to the east, for one day. In that time the arm moves on by one number. After 29 and a half days it is New Moon again. Look through the window: that is the Moon as you see it from the north of the Earth."),
    ]

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
