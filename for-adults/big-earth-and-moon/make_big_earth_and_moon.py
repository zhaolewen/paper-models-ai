# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""The Earth and Moon model at 1.5 times the size, 1:69 million, of 120 g paper. Run: uv run make_big_earth_and_moon.py
More gores (18 and 12), and joints that cross each other where a part is too big for A4. Maps and globes come from ../earth-and-moon."""
import sys, random
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "earth-and-moon"))
from make_earth_and_moon import *
HERE = Path(__file__).resolve().parent

RE, RM = 93., 25.35                                       # radius of the Earth and the Moon
Z, ORB = 136., 143.                                       # height of both centres, distance of the Moon
BI, BO, BW = 97.5, 107.5, 10.5                            # bracket: inner and outer radius, half its width
RB, HB, SEAM = 126., 14., 22.5                            # base; direction of the seam in its top, the seam in the bottom is at right angles
STRIPS = (("A", -180, 5), ("B", -80, 5), ("C", 20, 4), ("D", 100, 4)); ROCK = "#B79A78"

def big_map():
    """the map of the small globe, with mountains and lakes"""
    E = earth_map(); land = next(g for g, f, l in E if f == LAND); soft = lambda p: Polygon(p).buffer(-.6).buffer(1.4).buffer(-.8)
    rock = [[(72, 35), (75, 38), (82, 36), (92, 33), (102, 33), (103, 28), (96, 27), (88, 27), (80, 29), (74, 32)], [(-80, 1), (-76, 7), (-73, 7), (-76, -2), (-74, -11), (-67, -16), (-66, -24), (-68, -33), (-71, -44), (-74, -44), (-72, -30), (-71, -18), (-78, -9)], [(-150, 64), (-146, 60), (-134, 58), (-124, 50), (-118, 45), (-108, 36), (-104, 38), (-109, 45), (-114, 51), (-124, 59), (-135, 64)], [(5, 44), (7, 47.5), (15, 48), (15, 46), (9, 45.5)], [(40, 44.5), (49, 42), (47, 40), (41, 42)], [(57, 52), (57, 64), (62, 67), (62, 52)], [(35, 5), (35, 13), (40, 14), (42, 9), (39, 5)], [(145, -37), (149, -37.5), (152, -30), (150, -25), (148, -30)], [(-9, 30), (-5, 34), (4, 36), (4, 34), (-4, 31)], [(84, 48), (90, 52), (100, 52), (98, 49), (90, 46)]]
    lake = [[(-92, 46.7), (-88, 48.7), (-84.7, 46.8), (-87.5, 46.6)], [(-87.8, 42), (-87.5, 45), (-85.5, 45.8), (-86.4, 42)], [(-84, 45.8), (-80.3, 45), (-82, 43.2), (-83.5, 44)], [(-83, 41.8), (-79, 42.9), (-79.4, 42.4)], [(-79.6, 43.4), (-76.4, 44), (-76.6, 43.4)], [(31.8, -.5), (33.2, .4), (34.2, -.6), (33.2, -2.6), (31.9, -2.2)], [(104, 51.5), (109, 54.5), (110, 55.5), (107.5, 52.6)], [(30, -4), (31, -8.4), (30.4, -8.4), (29.3, -4)]]
    seas = unary_union([Polygon(p).buffer(.25) for p in lake])
    return E[:-3]+[(soft(p).intersection(land), ROCK, None) for p in rock]+E[-3:]+[(seas, SEA, None), (seas, None, COAST)]
def half_spider(s, key, name, c, r, n, w, l, up, hole, cut, group):
    """half of a disc on the equator with long flaps behind the seams; cut: direction of the straight edge, between two flaps"""
    c = V(*c); at = lambda a: c+r*V(math.cos(a), math.sin(a), 0); P, E = [at(rad(cut))], []; h = math.asin(w/2/r); d = 2*math.pi/n; A = [rad(cut)+(i+.5)*d for i in range(n//2)]
    for a in A: E.append((at(a-h), at(a+h))); P += [at(a-h-(d/2-h)*k) for k in (.67, .33)]+list(E[-1])+[at(a+h+(d/2-h)*k) for k in (.33, .67)]
    P.append(at(rad(cut)+math.pi)); P += [c+hole/2*V(math.cos(t), math.sin(t), 0) for t in np.linspace(rad(cut)+math.pi, rad(cut), 13)]
    pc = Piece("", "x"); P = P if up else P[::-1]; f = pc.add(P, at(rad(cut)), at(rad(cut)+math.pi))
    for p, q in E: pc.edge_tab(f, p, q, h=l, slope=.06, ins=.5)
    s.reg(key, name, pc, WHITE, group); q = Piece("", "x"); q.faces = [f]; s.show[key] = q; g = 1 if up else -1
    for a in A:
        t = V(-math.sin(a), math.cos(a), 0)*w/2*.93; e = [c+V(r*math.cos(b)*math.cos(a), r*math.cos(b)*math.sin(a), g*r*math.sin(b)) for b in (l/r*k/3 for k in range(4))]
        for u, v in zip(e, e[1:]): z = [u-t, u+t, v+t, v-t]; q.add(z if g > 0 else z[::-1]).fill = "#DCDCDC"

def build():
    s = Robot(file="big-earth-and-moon", title="Big Earth and Moon", sub="Turning globe with a Moon that goes round it, 1.5 times bigger, for adults", accent="#24497F", packing=(1.7, 2.), turns=dict(angles=range(0, 360, 90)), order=ORDER, long_list=True)
    s.joints = dict(tilt=("y", 0, Z), orbit=("z", 0, 0)); s.chains = dict(body=[], earth=["tilt"], moon=["orbit"]); B = s.block; E, L = big_map(), moon_map(); C, M = (0, 0, Z), (ORB, 0, Z)
    # Earth: four strips, 18 gores in all, on a double disc of four halves
    for (k, l0, n), w in zip(STRIPS, ("Pacific", "Atlantic", "Africa and India", "East Asia")):
        gores(s, k, f"Earth, {w}", RE, 18, l0, n, 86, (23, 31, 40, 49, 58, 68, 78), 4.2, .6, E, SEA, "earth"); s.show[k] = ball(C, RE, E, SEA, l0, l0+20*n, 86, 20/3)
        s.show[k+"0"] = ball(C, RE, E, SEA, l0, l0+20*n, 86, 20/3, n=round(360/20), bend=.45); s.group[k+"0"] = "earth"
    def name(lo, la, white, *words):                       # names, printed in the middle of a gore
        k, l0, n = next(t for t in STRIPS if t[1] <= lo < t[1]+20*t[2]); i = int((lo-l0)//20); assert lo == l0+20*i+10
        for j, t in enumerate(words): s.pieces[k].marks.append(((i+.5)*2*math.pi*RE/18, RE*rad(la)-j*2.9, t, 7, 0, float(white)))
    for t in ((-150, 12, 1, "PACIFIC", "OCEAN"), (-30, -14, 1, "ATLANTIC", "OCEAN"), (-50, 31, 1, "ATLANTIC", "OCEAN"), (70, -20, 1, "INDIAN", "OCEAN"), (170, 24, 1, "PACIFIC", "OCEAN"), (-110, -30, 1, "PACIFIC", "OCEAN"), (-90, 40, 0, "NORTH", "AMERICA"), (-50, -9, 0, "SOUTH", "AMERICA"), (30, 9, 0, "AFRICA"), (30, 52, 0, "EUROPE"), (110, 34, 0, "ASIA"), (130, -24, 0, "AUSTRALIA")): name(*t)
    for k, u, cut in (("U", 1, 0), ("L", -1, 80)):
        for i in (1, 2): half_spider(s, f"{k}{i}", f"Earth disc, {'upper' if u > 0 else 'lower'} half {i}", (0, 0, Z+u*.1), RE-.4, 18, 13, 40, u > 0, H2, cut+180*(i-1), "earth")
    for q in ("U1", "U2", "L1", "L2"): s.show[q].faces[0].soft = []
    s.tube("Y", "Sleeve", (0, 0, Z-92.6), (0, 0, Z+92.6), D2, 74, "earth")
    for k, u, w in (("PN", 1, "North Pole"), ("PS", -1, "South Pole")): pole_cap(s, k, w, C, RE, 86, u, 18.5, H, E, SEA if u > 0 else ICE, "earth")
    s.tube("X", "Axle", (0, 0, Z-BO-.3), (0, 0, Z+BO+.3), D, 80, "earth")
    for k, u, w in (("CN", 1, "north"), ("CS", -1, "south")): s.cap(k, f"Axle cap, {w}", (0, 0, Z+u*(BO+.7)), (0, 0, u), 9.4, STEEL, "earth")
    # bracket: every part in two pieces, and all four joints in different places
    a0, a1 = 270-TILT-9, 450-TILT+9; P = lambda r, y, a, b: [(x, y, Z+z) for x, z in arc(r, a, b, max(2, round((b-a)/4)))]; far = lambda a, b: (1000*math.cos(rad((a+b)/2)), 0, Z+1000*math.sin(rad((a+b)/2))); pol = (270-TILT, 270, 450-TILT)
    for g, w, m in ((1, "R", 330), (-1, "L", 343)):
        for i, (a, b) in enumerate(((a0, m), (m, a1)), 1):
            o, n = P(BO, g*BW, a, b), P(BI, g*BW, a, b); q = [V(*p) for p in o+n[::-1]]; e = (V(*o[-1]), V(*n[-1])); st, en = q[0], q[len(o)-1]; q = q if normal(q)[1]*g > 0 else q[::-1]; pc = Piece("", "x"); f = pc.add(q, st, en)
            if i == 1: pc.edge_tab(f, *e, h=9, slope=.12)
            s.reg(f"Q{w}{i}", f"Bracket side, {'right' if g > 0 else 'left'} {i}", pc, STEEL, "body")
    def holes(pc, r, a, b):
        for d in pol:
            if a < d < b: p = V(r*math.cos(rad(d)), 0, Z+r*math.sin(rad(d))); f = min(pc.faces, key=lambda f: np.linalg.norm(np.mean(f.p3, axis=0)-p)); pc.holes.append((*f.flat(p), H))
    for i, (a, b) in enumerate(((a0, 300), (300, a1)), 1):
        pc = strip("", P(BO, -BW+.15, a, b), P(BO, BW-.15, a, b), "x", C, closed=False, rear="x", front="x", side="x" if i == 1 else "", h=4.2); holes(pc, BO, a, b); s.reg(f"QO{i}", f"Bracket, outside {i}", soften(pc), STEEL, "body")
    for i, (a, b) in enumerate(((a0, 316), (316, a1)), 1):
        e = lambda y: ([P(BO, y, a, b)[0]] if i == 1 else [])+P(BI, y, a, b)+([P(BO, y, a, b)[-1]] if i == 2 else [])
        pc = strip("", e(-BW+.15), e(BW-.15), "x", far(a, b), closed=False, rear="x", front="x", side="x", bottom="x" if i == 1 else "", h=4.2) if i == 1 else strip("", e(-BW+.15), e(BW-.15), "x", far(a, b), closed=False, rear="x", front="x", side="x", h=4.2)
        k = 0 if abs(np.linalg.norm(np.mean(pc.faces[0].p3, axis=0)-V(*C))-BI) > 2 else -1 if abs(np.linalg.norm(np.mean(pc.faces[-1].p3, axis=0)-V(*C))-BI) > 2 else None; assert k is not None; g = pc.faces[k].p2
        ends = [f for f in pc.folds+pc.valleys if any(min(math.dist(f[0], p)+math.dist(f[1], q), math.dist(f[1], p)+math.dist(f[0], q)) < .01 for p, q in zip(g, g[1:]+g[:1]))]
        holes(pc, BI, a, b); soften(pc); pc.folds += [f for f in ends if f not in pc.folds]; s.reg(f"QI{i}", f"Bracket, inside {i}", pc, STEEL, "body")
    s.tube("V", "Column", (0, 0, -.2), (0, 0, Z-BI+.2), D, 80, "body")
    # base: top and bottom in two halves with crossed seams, a core and four beams under the seams
    r = random.Random(11); stars = []
    while len(stars) < 110:
        a, q = r.uniform(0, 2*math.pi), r.uniform(18, 84)
        if not (abs(a) < .5 or a > 5.8): stars.append(fl("top", disc(q*math.cos(a), q*math.sin(a), r.choice((.4, .6, .8, 1.1)), 8), WHITE))
    art = stars
    for i in range(8):
        a = i*math.pi/4; t = i*45; o = V(math.cos(a), math.sin(a)); u, v = -o, V(-o[1], o[0]); c = o*103; q = 6.5; at = lambda p: tuple(c+v*p[0]+u*p[1])      # read from the rim
        art.append(fl("top", [at(p) for p in disc(0, 0, q, 48)], "#46506E"))
        if i:
            k = 1 if t <= 180 else -1; lim = [(k*q*math.sin(b), q*math.cos(b)) for b in np.linspace(0, math.pi, 25)]; ter = [(k*q*math.cos(rad(t))*math.sin(b), q*math.cos(b)) for b in np.linspace(math.pi, 0, 25)]
            art.append(fl("top", [at(p) for p in lim+ter[1:-1]], "#F6F1DC"))
    art += [fl("top", disc(56, 0, 7, 36), GOLD)]+[ln("top", *[(56+q*math.cos(b), q*math.sin(b)) for q in (8.4, 11)], w=.9, c=GOLD) for b in np.arange(16)*math.pi/8]
    day = lambda d: rad(d*360/29.53); art += [ln("top", *[(q*math.cos(day(d)), q*math.sin(day(d))) for q in (122.6, RB-.1)], w=.35, c=WHITE) for d in range(30)]
    half = lambda a, z: [(RB*math.cos(t), RB*math.sin(t), z) for t in np.linspace(rad(a), rad(a)+math.pi, 61)]+[(H/2*math.cos(t), H/2*math.sin(t), z) for t in np.linspace(rad(a)+math.pi, rad(a), 13)]
    for k, z, w, a, seam in (("G", HB, "Base, top", art, SEAM), ("N", 0, "Base, bottom", (), SEAM+90)):
        for i in (1, 2):
            p = half(seam+180*(i-1), z); q = p if z else p[::-1]; pc = Piece("", "x"); pc.add(q, V(*p[0]), V(*p[60])); s.reg(f"{k}{i}", f"{w} {i}", pc, NIGHT if z else WHITE, "body", a)
    def say(t, a, q, size):
        k = "G1" if 0 < (math.degrees(a)-SEAM) % 360 < 180 else "G2"; f = s.pieces[k].faces[0]; x, y = f.flat(V(q*math.cos(a), q*math.sin(a), HB)); d = f.flat(V(q*math.cos(a)-math.sin(a), q*math.sin(a)+math.cos(a), HB)); s.pieces[k].marks.append((x, y, t, size, math.degrees(math.atan2(d[1]-y, d[0]-x)), 1.))
    for i, t in enumerate(("New Moon", "Waxing crescent", "First quarter", "Waxing gibbous", "Full Moon", "Waning gibbous", "Last quarter", "Waning crescent")): say(t, i*math.pi/4, 91, 9)
    for d in range(30): say(str(d), day(d), 119.6, 7)
    say("to the Sun", 0, 72, 8)
    for i in (1, 2, 3):
        A = [((RB-.2)*math.cos(rad(b)), (RB-.2)*math.sin(rad(b))) for b in np.linspace(120*i-60, 120*i+60, 41)]; pc = strip("", [(*p, .15) for p in A], [(*p, HB-.15) for p in A], "x", (0, 0, HB/2), closed=False, rear="x", front="x", side="x", h=4)
        s.reg(f"R{i}", f"Base rim {i}", soften(pc), NIGHT, "body")
        for f in pc.faces[::2]: q = V(*np.mean([f.flat(p) for p in f.p3], axis=0))+V(r.uniform(-1.8, 1.8), r.uniform(-1.8, 1.8)); f.art.append((disc(*q, r.choice((.4, .6, .8, 1.)), 8), WHITE, None, 0, True))
    def turn(P, d): c, q = math.cos(rad(d)), math.sin(rad(d)); return [(x*c-y*q, x*q+y*c, z) for x, y, z in P]
    B("K", "Base core", [turn(boxsec(-18, 18, -18, 18, z), SEAM) for z in (.2, HB-.2)], WHITE, "body", [], [((0, 0, z), H) for z in (.2, HB-.2)])
    for i in range(4): B(f"I{i+1}", f"Beam {i+1}", [turn([(x, -6, .2), (x, 6, .2), (x, 6, HB-.2), (x, -6, HB-.2)], SEAM+90*i) for x in (18.4, 121)], WHITE, "body", caps="", h=4)
    # arm with a window, mast
    z0, z1 = HB+.3, HB+7.3; X0, X1, W0, W1, y0, y1 = -12, ORB+11.5, 95, 123.5, 9.5, 6.9; B("J", "Moon arm", [[(x, -y0, z0), (x, y0, z0), (x, y0, z1), (x, -y0, z1)] for x in (X0, X1)], GOLD, "moon", [], [((x, 0, z), H) for x in (0, ORB) for z in (z0, z1)], h=4)
    for f in s.pieces["J"].faces:
        if abs(f.n[2]) > .9: s.pieces["J"].cuts.append([f.flat(V(x, y, f.p3[0][2])) for x, y in R(W0, -y1, W1, y1)])
    q = Piece("", "x")
    for z in (z0, z1):
        for x0, b0, x1, b1 in ((X0, -y0, W0, y0), (W1, -y0, X1, y0), (W0, -y0, W1, -y1), (W0, y1, W1, y0)):
            p = [V(*t) for t in boxsec(x0, x1, b0, b1, z)]; f = q.add(p if z == z1 else p[::-1]); f.fill = GOLD
            for a, b in zip(f.p3, f.p3[1:]+f.p3[:1]):
                if a[0] == b[0] and a[0] in (W0, W1): f.soft.append((f.flat(a), f.flat(b)))
    for f in s.pieces["J"].faces:
        if abs(f.n[2]) < .5: q.add(f.p3).fill = GOLD
    s.show["J"] = q
    s.tube("T", "Mast", (ORB, 0, z0-.2), (ORB, 0, Z+.4), D, 80, "moon"); s.cap("CM", "Mast cap", (ORB, 0, z0-.7), (0, 0, -1), 9.4, STEEL, "moon")
    # Moon: one strip of twelve gores; longitude 0, the near side, faces the Earth
    gores(s, "M", "Moon", RM, 12, -180, 12, 78, (33, 44, 55, 66, 75), 3.2, .5, L, GREY1, "moon"); s.show["M"] = ball(M, RM, L, GREY1, -180, 180, 78, 7.5, turn=180); s.show["M0"] = ball(M, RM, L, GREY1, -180, 180, 78, 7.5, turn=180, n=12, bend=.45); s.group["M0"] = "moon"
    for k, u in (("MU", 1), ("MD", -1)): spider(s, k, f"Moon disc, {'upper' if u > 0 else 'lower'}", (ORB, 0, Z+u*.1), RM-.4, 12, 7, 15, u > 0, H, "moon")
    for k, u, h, w in (("MN", 1, 0, "Moon, north"), ("MS", -1, H, "Moon, south")): pole_cap(s, k, w, M, RM, 78, u, 10.5, h, L, GREY1, "moon", turn=180)
    return s
ORDER = "CS QR2 L1 N1 U2 PS MN L2 QL2 M QI2 G1 U1 X I2 CN Y C T I1 QO1 I4 J MU QR1 D R2 A CM G2 QL1 MD R1 K MS B QO2 PN R3 I3 QI1 N2 V".split()
POSE = dict(tilt=TILT, orbit=125)

def words(s):
    I = s.items; inner = ("U1", "U2", "L1", "L2", "MU", "MD", "K", "Y", "I1", "I2", "I3", "I4"); ev = [k for k in s.pieces if k not in inner]; el = [k for k, *_ in STRIPS]; earth = el+["PN", "PS"]; ds = ["U1", "U2", "L1", "L2"]; sd = ["QR1", "QR2", "QL1", "QL2"]; st = ["QO1", "QO2", "QI1", "QI2"]; br = sd+st; bm = ["I1", "I2", "I3", "I4"]; rim = ["R1", "R2", "R3"]; base = ["G1", "G2", "N1", "N2"]+rim; up = lambda k, z: {k: (0, 0, z)}
    away = lambda l0, n, d: (d*math.cos(rad(l0+10*n)), d*math.sin(rad(l0+10*n)), 0); c, q = math.cos(rad(SEAM+90)), math.sin(rad(SEAM+90))
    s.cover = [(I(ev, pose=POSE), (70, 16), (112, 30, 176, 158))]
    s.intro = lambda n, p, colour: [("Size", ["24 cm tall, on a base of 25 cm. The Earth is 18.6 cm across, the Moon 5.1 cm.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["The Earth turns on its axis, which leans over by 23.4 degrees. The Moon goes round the Earth and always shows it the same side. The window in its arm shows the phase of the Moon and the day."]),
        ("True to scale", ["The Earth and the Moon have the same scale, 1:69 million. Only the distance is too small: the Moon should be 5.6 m away!"]),
        ("You need", ["Paper: A4 printing paper, 120 g, for all pages.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all holes and windows while the part is still flat."])]
    s.names = [("A B C D P", "Earth, caps of the poles"), ("U L Y", "discs and sleeve in the Earth"), ("X V T", "axle, column, mast"), ("QR QL", "bracket, sides"), ("QO QI", "bracket, outside and inside strips"), ("G N R", "base: top, bottom, rim"), ("K I", "core and beams in the base"), ("J", "arm of the Moon"), ("M", "Moon with its discs and caps"), ("C", "round caps (CN CS CM)")]
    s.steps = [
    ("Inside the Earth", ds+["X", "Y"], I(ds+["Y0"], move={**{k: (0, 0, 14) for k in ("U1", "U2")}, **{k: (0, 0, -14) for k in ("L1", "L2")}}), (35, 24), "Roll the axle X round a pencil and glue the last turn. Roll the sleeve Y loosely round X, glue its last turn and pull X out: X must turn easily in Y. Lay U1 and U2 side by side. Glue L1 and L2 on them, back to back and flap on flap, with their seam across the other one. Push Y through to the middle and glue it. Fold the flaps up and down."),
    ("Strips round the disc", el, I([k+"0" for k in el]+ds+["Y0"], move={k+"0": away(l0, n, 46) for k, l0, n in STRIPS}), (-15, 16), "The gores are the pointed segments. Cut between them up to 9 mm from the equator. Pull each one over the edge of a table to make it round. Glue A, B, C and D round the disc in this order, to the east, with the equator on its edge. Every seam lies on the middle of a long flap, also where two strips meet. Let it dry."),
    ("Close the Earth", ["PN", "PS"], I(earth, move={**up("PN", 24), **up("PS", -24)}), (70, 20), "Close the north first: glue each small flap behind the next gore, one gore after the other. Fold the flaps of the sleeve open over the tips and glue them. Do the south in the same way. Glue the caps PN and PS on top. Turn PN until the coast of Greenland fits."),
    ("Bracket", br, I(br, move={**{k: (0, 30, 0) for k in ("QR1", "QR2")}, **{k: (0, -30, 0) for k in ("QL1", "QL2")}, "QO1": (-10, 0, -26), "QO2": (22, 0, -14)}), (30, 14), "First glue the two pieces of each side and each strip together: 1 has the flap, 2 goes on it. Lay the sides on the table for this, so that they stay flat. Bend the strips, don't fold them. Glue QI between the sides QR and QL, along the inner edge. Its ends close the bracket. The joints all lie in different places."),
    ("Column", ["V"], I(["V0"]+st, sd, {**up("V0", -40), "QO1": (0, 0, -20), "QO2": (0, 0, -20)}), (30, 10), "Roll the column V round the pencil. Push it through the lowest hole of QI from outside, fold its flaps open on the inside of the bracket and glue them flat. When this is dry, slide QO over the column and glue it on the outer edge of the bracket."),
    ("Base", base+["K"]+bm, I(base+["K"]+bm, move={"G1": (26*c, 26*q, 46), "G2": (-26*c, -26*q, 46), "N1": (0, 0, -14), "N2": (0, 0, -14)}), (20, 34), "Glue the core K and the beams I as boxes. Glue K in the middle of the bottom N, hole on hole. Two beams lie on the seam of N, from K to 5 mm from the edge; the other two at right angles. Glue the rims R to a ring round N, flaps inside. Glue G1 and G2 on top: their seam lies over the other two beams."),
    ("Moon on its mast", ["MU", "MD", "M", "T", "J", "CM"], I(["MU", "MD", "M0", "T0", "J", "CM"], move={"M0": (0, 0, 62), "CM": (0, 0, -14)}), (40, 14), "Glue the arm J as a box with open windows. Roll the mast T. Glue MU and MD back to back, push T through, fold its flaps open on MU and glue them. Slide the cap MS over T from below. Push T through the end of the arm, fold its flaps open under the arm, glue them and add the cap CM."),
    ("Close the Moon", ["M", "MN", "MS"], I(["M", "MN", "MS"], ["T", "J"], {**up("MN", 14), **up("MS", -14)}), (-20, 10), "Cut between the gores of M up to 3 mm from the equator. Make them round and glue M on the disc, like the Earth. The large dark seas must look back along the arm, to the Earth. Close the south, then the north. Glue the caps MS and MN over the tips."),
    ("Arm and bracket", [], I(["J", "T", "M", "MN", "MS", "CM"]+br+["V"], base, {**{k: (0, 0, 44) for k in br+["V"]}, **{k: (0, 0, 16) for k in ("J", "T", "M", "MN", "MS", "CM")}}, dict(orbit=125)), (70, 16), "Push the column V through the arm J and the base. The high end of the bracket points to the Sun on the base. Leave about 6 mm between arm and bracket. Fold the flaps of V open under the base and glue them. No glue on the arm: it must turn freely."),
    ("Earth in the bracket", ["X", "CN", "CS"], I(earth+["X0", "CN", "CS"], br+base+["V"], {"X0": (39, 0, 90), "CN": (53, 0, 122)}, dict(tilt=TILT)), (70, 14), "Hold the Earth in the bracket, with the North Pole at the high end. Push the axle X through the bracket, the Earth and the bracket. Fold its flaps open on the outside and glue them. Glue the caps CN and CS on. No glue on the Earth: it must spin. To use it: the Sun shines from the side of the New Moon. One turn of the Earth to the east is one day, and the arm moves on by one number. The window shows the Moon as you see it from the north."),
    ]

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
