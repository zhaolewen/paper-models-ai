# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Christmas livery for the Double-Deck Glider: same parts, new paint. Run: uv run make_santa_double_deck_glider.py"""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "double-deck-glider"), str(HERE.parent / "shared")]
import make_double_deck_glider as m
from make_double_deck_glider import *
from papercraft import _parts
HERE = Path(__file__).resolve().parent      # the imports above bring their own HERE

RED, DRED, GREEN, SNOW, GOLD, ICE = "#C3272F", "#8E1820", "#1F5B43", "#FFFFFF", "#F2B93B", "#E3ECF0"
WARM, SKIN, PINK, BLUE, DARK = "#FFE08A", "#F3C9A5", "#E58B7B", "#5B9FC4", "#3A2B2B"
def star(cx, cy, r, turn=math.pi/2): return [(cx+(r if i % 2 == 0 else r*.42)*math.cos(turn+math.pi*i/5), cy+(r if i % 2 == 0 else r*.42)*math.sin(turn+math.pi*i/5)) for i in range(10)]
def ell(cx, cy, a, b, rot=0): return [(cx+a*math.cos(t)*math.cos(rot)-b*math.sin(t)*math.sin(rot), cy+a*math.cos(t)*math.sin(rot)+b*math.sin(t)*math.cos(rot)) for t in np.linspace(0, 2*math.pi, 30, endpoint=False)]
def fat(L, w): return LineString(L).buffer(w/2)
def outline(shapes): return list(unary_union(shapes).exterior.coords)[:-1]
def snow_line(x0, x1, base, amp=2.6, step=9):
    """scalloped lower edge of a snow layer"""
    X = np.linspace(x0, x1, int((x1-x0)/1.2)); return [(x, base(x) - amp*abs(math.sin(math.pi*x/step))*(1+.5*math.sin(x*.37))) for x in X]
def flake(cx, cy, r):
    P = []
    for k in range(6):
        a = math.pi*k/3 + .26; p = lambda q, d=0: (cx+q*math.cos(a+d), cy+q*math.sin(a+d))
        P += [[(cx, cy), p(r)], [p(r*.55), p(r*.85, .28)], [p(r*.55), p(r*.85, -.28)]]
    return outline([fat(l, r*.13) for l in P])

def reindeer(x, z):
    """running to the nose (left), about 22 x 19 mm"""
    q = lambda L, w: fat([(x+a, z+b) for a, b in L], w)
    return outline([Polygon(ell(x+11, z+8, 6.2, 2.7)), q([(6.5, 9), (3.8, 13)], 2.6), Polygon(ell(x+2.4, z+13.6, 2.7, 1.4, .35)),
        q([(7, 7), (2.5, 4.5), (2, 1.5)], 1), q([(8, 6.5), (5, 2.5), (6.5, .5)], 1), q([(15, 7), (17.5, 3.8), (20.5, 2.2)], 1.1), q([(16, 7.5), (20, 5.5), (22, 3.4)], 1),
        q([(16.6, 9.4), (18.6, 10.8)], 1.1), q([(3.6, 14.2), (5, 17), (4, 19)], .75), q([(4.8, 16.6), (7.2, 18.6)], .75), q([(4.6, 15.6), (7.6, 16.2)], .75)])
def sledge(x, z):
    q = lambda L, w: fat([(x+a, z+b) for a, b in L], w)
    body = Polygon([(x+1, z+9), (x+2.5, z+4), (x+19, z+4), (x+23, z+13), (x+19.5, z+12), (x+17, z+8.4), (x+7, z+8)])
    run = [q([(-1.5, 4.5), (-2.5, 2.6), (-.5, 1), (22, 1)], .9), q([(5, 1), (5.5, 4.5)], .9), q([(16, 1), (16.5, 4.5)], .9)]
    man = [Polygon(ell(x+10, z+10.5, 3.6, 4.2)), Polygon(ell(x+9.3, z+15.4, 2.2, 2.2)), Polygon([(x+7.2, z+16.4), (x+11.6, z+16.4), (x+14.6, z+18.4), (x+10, z+20.2)]), q([(8, 12), (3.5, 11.5)], 1.6)]
    sack = [Polygon(ell(x+17, z+11.5, 4, 4.6))]
    return outline([body.buffer(.3)] + run + man + sack)

def santa(cx, cz):
    """Santa's face on the fin"""
    f = lambda pts, col, **k: ("side", dict(pts=pts, fill=col, w=.2) | k); L = []
    beard = outline([Polygon(disc(cx, cz-8, 12.5))] + [Polygon(disc(cx+14*math.cos(a), cz-6+14.5*math.sin(a), 4.2)) for a in np.linspace(math.pi*.98, math.pi*2.02, 9)])
    L += [f(beard, SNOW), f(ell(cx, cz+1, 11, 8.5), SKIN), f([(cx-12.5, cz+5), (cx+12.5, cz+5), (cx+17, cz+18), (cx+25, cz+21), (cx+16, cz+26), (cx+3, cz+22)], RED), f(disc(cx+25.5, cz+20.5, 3.8), SNOW)]
    L += [f(outline([fat([(cx-12, cz+5.5), (cx+12, cz+5.5)], 5.6)]), SNOW)]
    for s in (-1, 1): L += [f(ell(cx+s*4.6, cz-6.2, 5.6, 2.7, -s*.35), SNOW), f(disc(cx+s*4.2, cz-.2, 1.1), DARK, stroke=None), f(disc(cx+s*7.4, cz-2.6, 1.8), PINK, stroke=None)]
    return L + [f(disc(cx, cz-3.2, 2.3), PINK), f(ell(cx, cz-10.4, 2.4, 1.3), DRED, stroke=None)]

def paint():
    ln = lambda *p, **k: dict(pts=list(p), closed=False, w=.15) | k
    base = dict(fus=RED, tailend=RED, wing=ICE, eng=SNOW, noz=GOLD, hstab=ICE, fin=GREEN)
    F = []; GF, GW = guides()
    fill = lambda v, pts, col, **k: (v, dict(pts=pts, fill=col, stroke=None) | k)
    # green tail with white and gold bands
    F += [fill("side", [(416, -45), (508, 45), (620, 45), (620, -45)], SNOW), fill("side", [(422, -45), (514, 45), (620, 45), (620, -45)], GOLD), fill("side", [(426, -45), (518, 45), (620, 45), (620, -45)], GREEN)]
    F += [fill("bot", R(428, -9, 620, 9), SNOW), fill("bot", R(434, -9, 620, 9), GOLD), fill("bot", R(438, -9, 620, 9), GREEN)]
    for x, z in ((466, -6), (486, 6), (536, 6), (468, 13), (572, 17)): F.append(fill("side", star(x, z, 3.2), GOLD))
    # snow on the roof
    top = lambda x: np.interp(x, [44, 75, 110, 430, 602], [26, 27, 27, 26.5, 17.5])
    F += [("side", dict(pts=snow_line(44, 602, top) + [(603, 60), (44, 60)], fill=SNOW, stroke=None)), fill("top", R(44, -7, 603, 7), SNOW)]
    # lit windows, doors, fairy lights
    for x in np.arange(110, 420, 5.3): F.append(fill("side", R(x, 17.6, x+1.7, 20), WARM))
    for x in np.arange(64, 410, 5.3): F.append(fill("side", R(x, .6, x+1.7, 3), WARM))
    for x in (56, 160, 330): F.append(("side", dict(pts=R(x-4.6, -3.5, x+1, 7), fill=RED, stroke=SNOW, w=.3)))
    wire = lambda x: 13.8 - 3.2*abs(math.sin(math.pi*(x-64)/42.4))
    F.append(("side", ln(*[(x, wire(x)) for x in np.arange(64, 404, 2)], stroke=GREEN, w=.5)))
    for i, x in enumerate(np.arange(64, 404, 10.6)): F.append(fill("side", ell(x, wire(x)-1.7, 1.35, 2), (GOLD, SNOW, "#4FA37C", BLUE)[i % 4]))
    F += [("side", dict(pts=[(23, 3), (35, 4.5), (36.5, 10.5), (23, 9)], fill="#22323B", stroke=SNOW, w=.3)), fill("top", R(20.5, -12, 26.5, 12), "#22323B"), ("top", ln((20, 0), (27, 0), w=.5, stroke=SNOW))]
    # Santa's sledge along the front, below the windows
    Z = -24
    F.append(("side", ln((62, Z+10), (90, Z+9.5), (116, Z+9.5), (143, Z+11.5), stroke=GOLD, w=.4)))
    for x in (58, 85, 112): F.append(fill("side", reindeer(x, Z), GOLD))
    F.append(fill("side", sledge(140, Z), GOLD))
    F += GF
    W, H = [], []; xb = BAL["xcg"]
    for s in (1, -1):
        w = lambda y, f: (wing(y)[0]+f*wing(y)[1], s*y)
        for v in ("top", "bot"):
            W += [(v, ln(w(36, .13), w(272, .13))), (v, ln(w(36, .72), w(YK, .72), w(272, .705)))] + [(v, ln(w(y, .72), w(y, 1))) for y in (75, 118, 160, 215, 262)]
        for k in range(6): W.append(fill("top", [w(272+k*10, 0), w(277+k*10, 0), w(283+k*10, 1), w(278+k*10, 1)], RED))     # candy cane tips
        for y, t, r in ((70, .47, 15), (178, .45, 11), (232, .45, 8)): c = w(y, t); W.append(fill("top", flake(*c, r), BLUE))
        for y, t, r in ((124, .46, 13), (205, .42, 6), (98, .3, 5), (100, .62, 5)): c = w(y, t); W.append(fill("top", star(*c, r, math.pi), GOLD))
        W.append(fill("bot", [(xb, s*42), (xb+6, s*36), (xb+6, s*48)], "#FFE14D", stroke=INK, w=.2))
        e = lambda y, f: (np.interp(y, [0, 22, 122, 126], [504, 521.4, 584, 604])*(1-f) + np.interp(y, [0, 14, 126], [550, 550, 604])*f, s*y)
        for v in ("top", "bot"): H += [(v, ln(e(26, .72), e(100, .72))), (v, ln(e(20, 0), e(20, 1), w=.12))]
        for k in range(3): H.append(fill("top", [e(101+k*8, 0), e(105+k*8, 0), e(108+k*8, 1), e(104+k*8, 1)], RED))
        H.append(fill("top", flake(*e(52, .45), 9), BLUE)); H.append(fill("top", star(*e(80, .45), 5, math.pi), GOLD))
    fin = [("side", ln((545, 40), (594, 146)))] + [fill("side", star(588, 136, 6), GOLD), fill("side", flake(508, 60, 6.5), SNOW), fill("side", flake(573, 58, 5), SNOW), fill("side", star(540, 55, 4.5), GOLD)]
    fin += [("side", dict(pts=snow_line(455, 575, lambda x: topz(x)+7.5, -3, 11) + [(575, 0), (455, 0)], fill=SNOW, stroke=None))] + santa(553, 91)
    W += GW; structure()
    M = dict(fus=F, tailend=F, wing=W, hstab=H+FOOT, fin=fin)
    for pc in m.pieces.values():
        if pc.comp not in base: continue
        candy = None
        if pc.comp == "eng":                         # candy cane engines, drawn on the flat part so the stripes run round
            x0, y0, x1, y1 = unary_union([Polygon(f.p2) for f in pc.faces]).bounds; n = 12
            candy = [Polygon([(x0+a, y0-2), (x0+a+4.6, y0-2), (x0+a+4.6+16, y1+2), (x0+a+16, y1+2)]) for a in np.arange(-30, x1-x0+10, 9.2)]
        for f in pc.faces:
            f.art = []; f.fill = base[pc.comp]
            for g in candy or []:
                for r in _parts(g.intersection(Polygon(f.p2))):
                    if r.geom_type == "Polygon" and r.area > .02:
                        f.art.append((list(r.exterior.coords), RED, None, 0, True))
                        for l in _parts(g.exterior.intersection(Polygon(f.p2).buffer(-.02))): f.art.append((list(l.coords), None, "BW", .15, False))
            for v, kw in M.get(pc.comp, []): mark(f, v, **kw)

if __name__ == "__main__":
    m.HERE, m.TITLE, m.FILE, m.SUB, m.TEAL, m.paint = HERE, "Santa's Double-Deck Glider", "santa-double-deck-glider", "Christmas edition: a 1:120 paper airliner built to glide, for adults", RED, paint
    m.main()
