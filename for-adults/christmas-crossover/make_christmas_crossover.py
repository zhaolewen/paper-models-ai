# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Christmas version of the Electric Crossover: the same car in red, with snow, lights, a tree on the roof and presents in the trunk. Run: uv run make_christmas_crossover.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "electric-crossover"))
import make_electric_crossover as car
from make_electric_crossover import *
HERE = Path(__file__).resolve().parent                    # the import above brings its own HERE
RED, DEEP, GREEN, PINE, SNOW, GOLD, WARM, ICE, WOOD, SKY = "#B8242C", "#8E1820", "#2F6B4F", "#1F5B43", "#FFFFFF", "#F2B93B", "#FFE08A", "#9FC4D6", "#8A5A33", "#5B9FC4"
car.BLUE, car.BLUE2, car.LINE, car.SEAT, car.RED2 = RED, DEEP, DEEP, GREEN, "#F0583F"
star = lambda x, y, r, t0=math.pi/2: [(x+r*(1 if i % 2 == 0 else .42)*math.cos(t0+math.pi*i/5), y+r*(1 if i % 2 == 0 else .42)*math.sin(t0+math.pi*i/5)) for i in range(10)]
def flake(x, y, r):
    """snowflake as one closed shape, so that it can be coloured in"""
    L = []
    for k in range(6):
        a = math.pi*k/3+.26; p = lambda q, d=0: (x+q*math.cos(a+d), y+q*math.sin(a+d)); L += [[(x, y), p(r)], [p(r*.55), p(r*.85, .28)], [p(r*.55), p(r*.85, -.28)]]
    return list(unary_union([LineString(l).buffer(r*.07) for l in L]).exterior.coords)[:-1]
def drift(x0, x1, z, amp=3.2, step=11.):
    """wavy upper edge of a snow drift"""
    return [(x0, 0), (x1, 0)]+[(x, z+amp*abs(math.sin(math.pi*x/step))*(1+.4*math.sin(x*.31))) for x in np.linspace(x1, x0, 200)]
def lights(v, z=46.2, step=14):
    """string of lights along the side; the same places on the body and on the door, so that it runs on"""
    X = np.linspace(15, 221, 260); out = [ln(v, *[(x, z-1.8*math.sin(math.pi*(x % step)/step)) for x in X], w=.35, c=PINE)]
    for i in range(1, 16): x = i*step+step/2; out.append(fl(v, disc(x, z-3.1, 1.25, 16), (GOLD, SNOW, SKY)[i % 3]))
    return out

def build():
    s = car.build(); s.file, s.title, s.sub, s.accent, B = "christmas-crossover", "Christmas Crossover", "1:20 car with a tree on the roof and presents, for adults", RED, s.block; s.packing = (1.7, 2.); s.__class__ = Pages
    # sides and doors: a drift of snow, lights and a wish. The snow comes first, so that the wheel arches stay dark
    for g, L, view in ((1, "R", "right"), (-1, "L", "left")):
        wish = lights(view)+write(view, "MERRY CHRISTMAS", 116.5, 29.5, 5.6, GOLD, .95)
        snow = fl(view, drift(0, 240, 20.5), SNOW); s.art["S"+L] = [snow]+s.art["S"+L]+wish; s.art["D"+L] = [snow]+s.art["D"+L]+wish
        s.art["Z"+L].append(fl("top", R(0, -99, 200, 99), SNOW))
    s.art["O"] += [fl("top", flake(36, 0, 14.5), SNOW)]+[fl("top", star(x, g*y, r, math.pi), GOLD) for g in (1, -1) for x, y, r in ((24, 22, 3.6), (47, 21, 2.6), (38, 33.5, 2.2), (17, 9, 1.8))]
    s.art["N"] += [fl("front", disc(0, 29, 6.6), GREEN), fl("front", disc(0, 29, 3.4), RED)]+[fl("front", disc(5*math.cos(t), 29+5*math.sin(t), .75, 12), (GOLD, SNOW)[i % 2]) for i, t in enumerate(np.arange(10)*math.pi/5+.3)]+mir("front", [(0, 23.6), (4.2, 26), (4.2, 21.2)], GOLD)
    s.art["B"] += [fl("back", star(g*40, 33.5, 3.2), GOLD) for g in (1, -1)]
    s.art["G"] += write("back", "NOEL", 0, 42.2, 4., PINE, .8)+[fl("back", flake(g*20.5, 43, 4.6), SNOW) for g in (1, -1)]
    s.art["T"] += [fl("top", flake(x, y, r), ICE) for x, y, r in ((160, 21, 4), (171, 4, 3), (163, -20, 5), (120, 22, 3), (126, -21, 3.6), (142, 25, 2.4))]
    s.colour["C"] = s.colour["K"] = DEEP; s.art["C"] = [fl("top", R(65, -46, 168, 46), DEEP)]
    for k in ("W1R", "W1L", "W2R", "W2L"):                # wheels like sweets
        c = AX[int(k[1])-1]; p = lambda r, t: (c+r*math.cos(t), WR+r*math.sin(t)); q = [fl("side", disc(c, WR, 13.4, 48), SNOW)]
        for i in range(6): a = i*math.pi/3; q.append(fl("side", [p(r, a+.045*r) for r in np.linspace(2, 13.2, 10)]+[p(13.2, a+.045*13.2+d) for d in (.17, .35)]+[p(r, a+.045*r+.52) for r in np.linspace(13.2, 2, 10)], RED))
        s.art[k+"f"] = q+[fl("side", star(c, WR, 4.2), GOLD)]
    # tree lying on the roof, tied with ribbons: a closed box with six sides, thin at the tip
    zr, hexa = 80.7, lambda x, r: [(x, r*math.cos(t), zr+r*math.cos(math.pi/6)+r*math.sin(t)) for t in (np.arange(6)*math.pi/3)]
    tip, foot = 108, 166; tiers = []
    for i in range(5):
        a = tip+5+i*10.5; zig = [(a+(9.5 if j % 2 else 6.5), -30+j*3) for j in range(21)]
        for v in ("top", "bot"): tiers.append(ln(v, *zig, w=.7, c=SNOW))
    B("L", "Christmas tree", (hexa(tip, 3.), hexa(foot, 11.6)), PINE, "body", tiers+[fl(v, R(x, -200, x+3, 200), GOLD) for v in ("top", "side", "bot") for x in (127, 151)]+[fl("back", disc(0, zr+11.6*math.cos(math.pi/6), 4.6), WOOD), ln("back", *disc(0, zr+11.6*math.cos(math.pi/6), 2.6), w=.3, c=DARK)], h=4)
    # presents: loose in the trunk
    for key, name, x0, x1, y0, y1, h, c, r in (("LA", "Large present", 176, 200, -34, -8, 16, SKY, SNOW), ("LB", "Small present", 183, 193.5, 11, 21.5, 8, GOLD, RED)):
        z = 39.7; w = (x1-x0)/15; X, Y = (x0+x1)/2, (y0+y1)/2
        B(key, name, (boxsec(x0, x1, y0, y1, z), boxsec(x0, x1, y0, y1, z+h)), c, "body", [fl(v, R(X-w, 0, X+w, 99) if v == "side" else R(Y-w, 0, Y+w, 99), r) for v in ("side", "front", "back")]+[fl("top", R(X-w, -99, X+w, 99), r), fl("top", R(0, Y-w, 999, Y+w), r)]+[fl("top", [(X, Y), (X+3.4*w, Y+g*4*w), (X-.3*w, Y+g*4.3*w)], r) for g in (1, -1)], h=4)
    s.place(("L", "T"), ("LA", "K"), ("LB", "K")); return s
LAST = "W1Rt W2Lt PR L W1Lt PL LA W2Rt R".split()          # the last page has its own order, with all parts at right angles
class Pages(Robot):
    def plates(s, gap=1.7, cell=2.):
        for k, pc in s.pieces.items(): pc.label = f"{k}  {pc.name}"
        P = s.pieces; first = [k for k in car.ORDER if k not in LAST]; first.insert(first.index("T")+25, "LB"); assert sorted(first+LAST) == sorted(P)
        return pack([P[k] for k in first], gap=1.8, cell=cell)+pack([P[k] for k in LAST], gap=gap, cell=cell, angles=range(0, 360, 90))
EXTRA = ["L", "LA", "LB"]
def words(s):
    car.words(s, EXTRA); I = s.items; ev = list(s.pieces); pose = dict(doorR=62, doorL=-62, front=50, gate=-70); old = s.intro
    s.cover = [(I(ev, pose=dict(gate=-70, doorR=35)), (145, 30), (112, 88, 176, 108)), (I(ev), (35, 22), (174, 8, 112, 74))]
    def intro(n, p, colour):
        q = old(n, p, colour); q[0][1][0] = "24 cm long, 10 cm wide and 10 cm tall with the tree."; q[1][1][0] += " The presents are loose."; return q
    s.intro = intro; s.names.append(("L LA LB", "Christmas tree, presents"))
    s.steps[-1:] = [("Tree and presents", EXTRA, I(EXTRA, [k for k in ev if k not in EXTRA], {"L": (0, 0, 24), "LA": (26, 0, 22), "LB": (26, 0, 22)}, dict(gate=-70)), (145, 34), "Glue the tree L as a closed box: first the long flap, then the two ends. Glue it on the outline on the roof, with its thin tip to the front. Fold and glue the two presents. Put them in the trunk, or hide a tiny surprise inside before you close them."),
        ("Open and close", [], I(ev, pose=pose), (-125, 26), "Open everything a few times. If a door doesn't stay closed, fold its hinge sharply once more. If it catches on the frame, trim a little off its edge. Now drive home for Christmas!")]
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
