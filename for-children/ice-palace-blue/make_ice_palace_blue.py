# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Blue Moon Ice Palace: an original paper model on A4. Run: uv run make_ice_palace.py
Shares its drawing tools with ../winter-castle/make_castle.py. Sizes in millimetres."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "winter-castle"))
import make_castle as mc
from make_castle import poly, rect, wave, tri, ngon, place, Part, Page, fan, proj, CAM

MINT, LILAC, PEACH, ICE = "#A6D5F0", "#7FAEE3", "#CDE8F7", "#F3FAFE"
VIOLET, CORAL, MOON, INK = "#1F3F80", "#F0BE5A", "#FBE6A2", "#34537D"
FLOOR = "#DDEBF8"
HALL, HALL_H, LID, SKIRT = 50, 68, 54, 8
KEEP, KEEP_H, KEEP_T = 22, 55, 55
SIDE, TIP, RAD = 16, 36, 66
TOWERS = [(18, 75), (162, 75)]   # direction, height
STEPS_N, RISE, TREAD, STAIR_W = 5, 5, 8, 26
DOOR_Y, WALL_L = STEPS_N * RISE, STEPS_N * TREAD + 2
HALL_AP = HALL / 2 / math.tan(math.pi / 5)
SHARD, SHARD_S = 13, 32
RIM = 7                                            # folded edge of the base
BASE_N, BASE_R = 10, 91
BASE_W = 2 * BASE_R * math.sin(math.pi / BASE_N)
pos = lambda a, r=RAD: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
SHARDS = [(-50, 74), (-130, 74), (54, 72), (126, 72), (90, 68)]

def P(pts, fill, **k): return poly(pts, fill=fill, **{"stroke": INK, **k})

def facets(w, h, i):
    m = (lambda x: x) if i % 2 else (lambda x: 1 - x)
    q = lambda *pts: [(m(x) * w, y * h) for x, y in pts]
    c = [MINT, LILAC, PEACH]
    a, b, o, d, e = (0, .3), (1, .16), (.42, .52), (0, .74), (1, .68)
    return [P(q((0, 0), (1, 0), b, o, a), c[i % 3]), P(q(a, o, d), ICE), P(q(b, e, o), c[(i + 1) % 3]),
            P(q(d, o, e, (1, 1), (0, 1)), c[(i + 2) % 3])]

def tip_face(w, s, i):
    c = [MINT, LILAC, PEACH]
    m = (w / 2, s * .3)
    return [P([(0, 0), (w, 0), m], c[(i + 2) % 3]), P([(0, 0), m, (w / 2, s)], ICE), P([(w, 0), (w / 2, s), m], c[i % 3])]

def diamond(cx, cy, w, h):
    d = lambda k: [(cx, cy - h / 2 * k), (cx + w / 2 * k, cy), (cx, cy + h / 2 * k), (cx - w / 2 * k, cy)]
    return [P(d(1), CORAL), P(d(.68), VIOLET)]

def crescent(cx, cy, r):
    n = 24
    out = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in [math.radians(50 + 260 * k / n) for k in range(n + 1)]]
    x, y = out[0][0] - cx, r * math.sin(math.radians(50))
    c2, r2 = x + .25 * r, math.hypot(.25 * r, y)
    t0 = math.atan2(-y, -.25 * r) % (2 * math.pi); t1 = math.atan2(y, -.25 * r)
    inn = [(cx + c2 + r2 * math.cos(t0 + (t1 - t0) * k / n), cy + r2 * math.sin(t0 + (t1 - t0) * k / n)) for k in range(1, n)]
    return P(out + inn, MOON)

def tower_face(w, h, i):
    a = facets(w, h, i)
    for y in ([.8, .45] if h > 60 else [.7]):
        a += diamond(w / 2, h * y, w * .5, w * .95)
    return a

def hall_face(i):
    a = facets(HALL, HALL_H, i)
    if i == 0:
        D = DOOR_Y
        gate = lambda w, h: [(25 - w / 2, D), (25 + w / 2, D), (25 + w / 2, D + h * .6), (25, D + h), (25 - w / 2, D + h * .6)]
        a += [P(gate(21, 33), CORAL), P(gate(16, 28.5), VIOLET), P([(25, D), (25, D + 28.5)], None, stroke=MOON, w=.4, closed=False)]
        a += [crescent(21, D + 13, 2.6), crescent(29, D + 13, 2.6)] + diamond(7, 40, 8, 17) + diamond(43, 40, 8, 17)
    else:
        for x, h in ((10, 20), (25, 30), (40, 20)): a += diamond(x, 36, 9, h)
    return a

def skirt_outline():
    n, d = 9, LID / 9
    pts = [(LID, SKIRT), (0, SKIRT), (0, 5)]
    for i in range(n): pts += [((i + .5) * d, 0 if i % 2 == 0 else 2.2), ((i + 1) * d, 5)]
    return pts

def skirt_face(): return [P(skirt_outline(), ICE, stroke=None), rect(0, SKIRT - 2, LID, 2, fill=CORAL, stroke=INK)]

def lid_face():
    c = lambda s: ngon(5, s)
    return [P(c(LID), FLOOR, stroke=None), P(c(42), ICE), P(c(KEEP), "#FFFFFF", w=.3)]

def base_face():
    a = [P(ngon(BASE_N, BASE_W), FLOOR, stroke=None)]
    ap = BASE_R * math.cos(math.pi / BASE_N)
    y0 = -HALL_AP - STEPS_N * TREAD
    a.append(P([(-16, -ap), (16, -ap), (13, y0), (-13, y0)], MINT))
    a.append(rect(-STAIR_W / 2, y0, STAIR_W, STEPS_N * TREAD, fill="#FFFFFF", stroke=INK, w=.3))
    a.append(P(ngon(5, HALL), "#FFFFFF", w=.3))
    for t, _ in TOWERS: a.append(P(ngon(5, SIDE, *pos(t)), "#FFFFFF", w=.3))
    for t, r in SHARDS: a.append(P(ngon(4, SHARD, *pos(t, r)), PEACH, w=.3))
    return a

# stairs: one zigzag strip between two double-sided side walls
def riser(): return [rect(0, 0, STAIR_W, RISE, fill=LILAC, stroke=INK)]
def tread(): return [rect(0, 0, STAIR_W, TREAD, fill=ICE, stroke=INK), rect(0, 0, STAIR_W, 1.4, fill=PEACH, stroke=INK)]
WALL_O = [(0, 0), (WALL_L, 0), (WALL_L, 10), (0, 32)]          # x = 0 touches the hall
def side_wall():
    top = lambda x: 32 - 22 * x / WALL_L
    a = [P(WALL_O, MINT, stroke=None), P([(0, 0), (16, 0), (9, 15), (0, 19)], LILAC), P([(16, 0), (WALL_L, 0), (WALL_L, 6), (27, 9)], PEACH)]
    a.append(P([(0, 32), (0, 29), (WALL_L, 7), (WALL_L, 10)], CORAL))
    return a + [crescent(15.5, 16, 3.6)]

# paper owl, folded over the top of its head so that it stands up
OWL = [(4, 0), (16, 0), (20, 8), (19, 17), (14, 26), (6, 26), (1, 17), (0, 8)]
def owl_face(front):
    a = [P(OWL, "#FFFFFF", stroke=None)]
    a += [P([(4, 0), (0, 8), (1, 17), (5, 11)], LILAC), P([(16, 0), (20, 8), (19, 17), (15, 11)], LILAC)]
    if front:
        circ = lambda x, y, r: [(x + r * math.cos(k * math.pi / 12), y + r * math.sin(k * math.pi / 12)) for k in range(24)]
        for x in (6.8, 13.2):
            a += [P(circ(x, 18.5, 2.9), MOON), P(circ(x, 18.5, 1.2), VIOLET)]
        a.append(P([(8.8, 16.5), (11.2, 16.5), (10, 13.5)], CORAL))
        for x, y in ((8, 9), (12, 9), (10, 6)):
            a.append(P([(x - 1.2, y), (x, y - 1.6), (x + 1.2, y)], None, closed=False))
    return a

def crystal(page, name, x, y, w, h, s, n=5):
    p = Part(page, name); ins = 7 * math.tan(math.pi / n) + .3
    for i in range(n):
        X = x + i * w
        p.face([(0, 0), (w, 0), (w, h), (0, h)], tower_face(w, h, i), place(X, y))
        p.face(tri(w, s), tip_face(w, s, i), place(X, y + h))
        p.folds.append(((X, y + h), (X + w, y + h)))
        p.tab((X, y), (X + w, y), 7, ins, ins)
        p.tab((X + w, y + h), (X + w / 2, y + h + s), 4, 4 / math.tan(2 * math.atan(w / 2 / s)) + 1, 5)
        if i: p.folds.append(((X, y), (X, y + h)))
    p.tab((x + n * w, y), (x + n * w, y + h), 7, 3, 3)

def build():
    out = []
    g = Page("Base and owls", 210, 297); out.append(g)
    f = place(105, 192); mc.base(g, ngon(BASE_N, BASE_W), RIM, base_face(), PEACH, f)
    g.note(105, 195, "GREAT HALL", size=9, align="c"); g.note(105, 189, "door on the stairs side", size=7, align="c")
    g.note(105, 193 - HALL_AP - 21, "STAIRS", size=7, align="c")
    for t, h in TOWERS: 
        x, y = f(*pos(t)); g.note(x, y - 1, "TOWER", size=7, align="c")
    for k in range(4):
        x, y = 24 + 47 * k, 28
        o = Part(g, f"Owl {k+1}")
        o.face(OWL, owl_face(True), place(x, y)); o.face(OWL, owl_face(False), place(x + 20, y + 52, math.pi))
        o.folds.append(((x + 6, y + 26), (x + 14, y + 26)))
    g.note(105, 17, "SNOWY OWLS x 4: cut out, fold over the top of the head and stand them up.", size=8, align="c")

    g = Page("Great Hall, its roof and the moon"); out.append(g)
    p = Part(g, "Hall"); x, y = 18, 15.5; ins = 8 * math.tan(math.pi / 5) + .3
    for i in range(5):
        X = x + i * HALL
        p.face([(0, 0), (HALL, 0), (HALL, HALL_H), (0, HALL_H)], hall_face(i), place(X, y))
        p.tab((X, y), (X + HALL, y), 8, ins, ins); p.tab((X + HALL, y + HALL_H), (X, y + HALL_H), 8, ins, ins)
        if i: p.folds.append(((X, y), (X, y + HALL_H)))
    p.tab((x + 5 * HALL, y), (x + 5 * HALL, y + HALL_H), 7, 3, 3)
    g.note(14, 94, "GREAT HALL (5 sides)", size=8)
    l = Part(g, "Lid"); cx, cy, ap = 100, 141, LID / 2 / math.tan(math.pi / 5)
    l.face(ngon(5, LID), lid_face(), place(cx, cy))
    for k in range(5):
        q = place(cx, cy, 2 * math.pi * k / 5)
        l.face(skirt_outline(), skirt_face(), lambda a, b, q=q: q(a - LID / 2, b - ap - SKIRT))
        l.folds.append((q(-LID / 2, -ap), q(LID / 2, -ap)))
    g.note(cx, cy - 1, "BIG CRYSTAL", size=7, align="c")
    g.note(12, 187, "HALL ROOF: fold the icicles down.", size=8)
    m = Part(g, "Moon"); mx, my, r = 215, 140, 11
    for s in (-1, 1):
        half = math.acos(10 / r)
        ang = [half + (2 * math.pi - 2 * half) * k / 40 for k in range(41)]
        o = [(s * (10 - r * math.cos(t)), r * math.sin(t)) for t in ang]
        m.face(o, [P(o, VIOLET, stroke=None), crescent(s * 10, 0, 7)], place(mx, my))
    e = math.sqrt(r * r - 100); m.folds.append(((mx, my - e), (mx, my + e)))
    g.note(mx, my + 15, "MOON", size=8, align="c")
    g.note(mx, my - 18, "Fold around the top of a toothpick, glue the halves together.", size=8, align="c")

    g = Page("Big crystal and stairs"); out.append(g)
    crystal(g, "Big crystal", 20, 45, KEEP, KEEP_H, KEEP_T); g.note(17, 72, "BIG CRYSTAL (top of the hall)", size=8, rot=90, align="c")
    st = Part(g, "Stairs"); x, y = 160, 50; L = lambda y: ((x, y), (x + STAIR_W, y))
    st.tab(*L(y), 7, 2, 2)
    for i in range(STEPS_N):
        st.face([(0, 0), (STAIR_W, 0), (STAIR_W, RISE), (0, RISE)], riser(), place(x, y))
        if i: st.valleys.append(L(y))
        y += RISE; st.folds.append(L(y))
        st.face([(0, 0), (STAIR_W, 0), (STAIR_W, TREAD), (0, TREAD)], tread(), place(x, y)); y += TREAD
    st.tab(*L(y)[::-1], 5, 2, 2)
    g.note(x + 13, y + 8, "STAIRS", size=8, align="c")
    for k, t in enumerate(("Fold it like a zigzag:", "- - -  fold back", "......  fold forward")): g.note(x - 3, 35 - 5 * k, t, size=8)
    dx, dy = -WALL_L, 22.; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    def mirror(px, py):                       # reflect across the sloping top edge
        ax, ay = px - WALL_L, py - 10; k = 2 * (ax * dx + ay * dy)
        return WALL_L + k * dx - ax, 10 + k * dy - ay
    for j, (ox, oy, sg) in enumerate(((216, 116, 1), (268, 38, -1))):
        w = Part(g, f"Stair wall {j+1}"); f = lambda a, b, ox=ox, oy=oy, sg=sg: (ox + sg * a, oy + b)
        w.face(WALL_O, side_wall(), f); w.face(WALL_O, side_wall(), lambda a, b, f=f: f(*mirror(a, b)))
        w.folds.append((f(WALL_L, 10), f(0, 32)))
        e = [(f(0, 0), f(WALL_L, 0)), (f(0, 23), f(0, 1))]
        for p, q in e: w.tab(*((p, q) if sg > 0 else (q, p)), 7, 3, 3)
        g.note(242, oy - 13, f"STAIR WALL {j+1}", size=8, align="c")
    g.note(242, 16, "Stair walls: fold along the slope, glue both halves together.", size=8, align="c")

    g = Page("Two towers and little crystals"); out.append(g)
    for k in range(2):
        x = 45 + 120 * k; crystal(g, f"Tower {k+1}", x, 74, SIDE, 75, TIP); g.note(x - 3, 112, f"TOWER {k+1}", size=8, rot=90, align="c")
    for k in range(5):
        fan(g, f"Little crystal {k+1}", 38 + 55 * k, 58, 4, SHARD, SHARD_S, tip_face(SHARD, SHARD_S, k), tab=4)
    g.note(148, 13, "LITTLE CRYSTALS x 5", size=8, align="c")
    for k in (1, 2): mc.beam(out[::-1], f"Beam {k}", 140, RIM)
    return out

def draw_model(pen, X, Y, S):
    X, Y, S = X, Y - 9, .75
    light = (-.35, -.75, .56)
    def face(o, u, v, outline, art):
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        if sum(a*b for a, b in zip(n, CAM)) <= 0: return
        def f(x, y):
            q = proj([o[k] + x*u[k] + y*v[k] for k in range(3)]); return X + S*q[0], Y + S*q[1]
        pen.art(art, f, .82 + .18 * max(0, sum(a*b for a, b in zip(n, light)))); pen.art([P(outline, None)], f)
    def ring(cx, cy, z, n, w, outline, art, slant=0):
        ap = w / 2 / math.tan(math.pi / n)
        for i in range(n):
            t = -math.pi/2 + 2*math.pi*i/n
            N, U = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            v = (-N[0]*ap/slant, -N[1]*ap/slant, math.sqrt(slant**2-ap**2)/slant) if slant else (0, 0, 1)
            face((cx + ap*N[0] - w/2*U[0], cy + ap*N[1] - w/2*U[1], z), (*U, 0), v, outline, art(i))
        return z + math.sqrt(max(0, slant**2 - ap**2))
    sq = lambda w, h: [(0, 0), (w, 0), (w, h), (0, h)]
    flat = lambda z, outline, art: face((0, 0, z), (1, 0, 0), (0, 1, 0), outline, art)
    def tower(x, y, z, w, h, s):
        ring(x, y, z, 5, w, sq(w, h), lambda i: tower_face(w, h, i))
        return ring(x, y, z + h, 5, w, tri(w, s), lambda i: tip_face(w, s, i), s)
    def hall():
        ring(0, 0, 0, 5, HALL, sq(HALL, HALL_H), hall_face)
        ring(0, 0, HALL_H - SKIRT, 5, LID, skirt_outline(), lambda i: skirt_face())
        flat(HALL_H, ngon(5, LID), lid_face())
        z = tower(0, 0, HALL_H, KEEP, KEEP_H, KEEP_T)
        a, b = proj((0, 0, z - 1)), proj((0, 0, z + 8)); g = lambda x, y: (X + S*x, Y + S*y)
        c = (b[0], b[1] + 10)
        pen.art([P([a, b], None, w=.5, closed=False),
                 P([(c[0] + 11*math.cos(k*math.pi/20), c[1] + 11*math.sin(k*math.pi/20)) for k in range(40)], VIOLET), crescent(*c, 7)], g)
    ring(0, 0, -RIM, BASE_N, BASE_W, sq(BASE_W, RIM), lambda i: [P(sq(BASE_W, RIM), PEACH)]); flat(0, ngon(BASE_N, BASE_W), base_face())
    def stairs():
        flip = lambda art: [([(WALL_L - a, b) for a, b in pts], *rest) for pts, *rest in art]
        side = lambda x: face((x, -HALL_AP - WALL_L, 0), (0, 1, 0), (0, 0, 1), [(WALL_L - a, b) for a, b in WALL_O][::-1], flip(side_wall()))
        side(-STAIR_W / 2 - .5)
        for i in reversed(range(STEPS_N)):
            y = -HALL_AP - (STEPS_N - i) * TREAD
            face((-STAIR_W / 2, y, (i + 1) * RISE), (1, 0, 0), (0, 1, 0), sq(STAIR_W, TREAD), tread())
            face((-STAIR_W / 2, y, i * RISE), (1, 0, 0), (0, 0, 1), sq(STAIR_W, RISE), riser())
        side(STAIR_W / 2 + .5)
    items = [((0, 0), hall), ((0, -55), stairs)]
    for t, h in TOWERS:
        x, y = pos(t); items.append(((x, y), lambda x=x, y=y, h=h: tower(x, y, 0, SIDE, h, TIP)))
    for k, (t, r) in enumerate(SHARDS):
        x, y = pos(t, r); items.append(((x, y), lambda x=x, y=y, k=k: ring(x, y, 0, 4, SHARD, tri(SHARD, SHARD_S), lambda i: tip_face(SHARD, SHARD_S, k), SHARD_S)))
    for x, y in ((-29, -84), (29, -84), (-74, -92), (100, -48)):
        items.append(((x, y), lambda x=x, y=y: face((x - 10, y, 0 if math.hypot(x, y) < 88 else -RIM), (1, 0, 0), (0, .25, .968), OWL, owl_face(True))))
    for _, fn in sorted(items, key=lambda t: t[0][0]*math.sin(mc.AZ) - t[0][1]*math.cos(mc.AZ)): fn()

mc.HERE, mc.FILE, mc.TITLE, mc.ACCENT = HERE, "ice-palace-blue", "Blue Moon Ice Palace", VIOLET
mc.SUBTITLE = "An ice palace to print, cut, fold and glue"
mc.SIZE_NOTE = "Finished size: about 19 cm wide, 18 cm tall plus the moon."
mc.NEED = "1 toothpick for the moon"
mc.build, mc.draw_model = build, draw_model
mc.STEPS = mc.STEPS[:4] + [
    ("Great Hall:", "make a 5-sided box, fold the flaps in, glue it on the base, door on the stairs side. Fold the icicles of its roof down and glue the roof on top."),
    ("Stairs:", "glue the two stair walls beside the STAIRS box, flaps inside. Fold the steps in a zigzag and glue them between the walls, up to the door."),
    ("Towers:", "each one is one piece. Glue the long side flap, then close the point, one small flap at a time."),
    ("Put together:", "big crystal on the hall roof, towers on their marks, little crystals on the squares."),
    ("Finish:", "put the moon on a toothpick at the top. Owls guard the stairs."),
]
mc.main()
