# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Road bike, 1:5, own generic design, of 160 g paper only; the wheels, the fork and the cranks turn. Run: uv run make_road_bike.py
Construction: see shared/bike.py."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from bike import *

BLUE, NAVY, SUN = "#2C6FB3", "#1D3557", "#F2B632"
def wheelart(cx, cog):
    a = [("side", dict(pts=disc(cx, RW, 62.5, 60), fill=NAVY)), ("side", dict(pts=disc(cx, RW, 61, 60), w=.5, stroke=SUN)), ("side", dict(pts=disc(cx, RW, 14), fill=STEEL))]
    return a+([("right", dict(pts=disc(cx, RW, r), fill=c)) for r, c in ((13, GREY2), (11, STEEL), (9.5, GREY2))] if cog else [])

class Road(Bike):
    head, rake, front, rear, headtube, stemh = 73, 9., -118., 84., (83.6, 109.6), 12.
    main_colour, second, rim = BLUE, NAVY, DARK
    bands = ((0, 1, 2, 3, 4, 5), (5, 6, 7, 8), (8, 9)); lift, rest, basex = 8., 50., (-66, 28)
    def shape(s, xz):
        w0, w1 = s.headtube; ang = math.radians(73.5); u = P2(math.cos(ang), math.sin(ang)); axis = (P2(0, BBZ), u); fr, bk = shift(axis, 6.5), shift(axis, -6.5)
        hb, hf, ht, hk = xz(14.5, w0), xz(-6.5, w0), xz(-6.5, w1), xz(6.5, w1); low = line((0, 45.5), (1, 45.5)); a, b = meet(bk, low), (-9., 45.5)
        flat = line((0, 184), (1, 184)); pf, pb = meet(fr, flat), meet(bk, flat); s.post = ((pf[0]+pb[0])/2, 184)
        top = line(hk, P2(*meet(axis, line((0, 150), (1, 150))))); down = line(b, hb)
        return [a, b, hb, hf, ht, hk, meet(top, fr), pf, pb], [meet(shift(down, -12), shift(fr, 0)), meet(shift(down, -12), shift(top, -9)), meet(shift(top, -9), fr)]

    @property
    def stays(s):
        r = s.rear; return [(-6.5, 48.2), (9, 48.2), (r+1, 59.5), (r+7.5, 64), (r+7.5, 73), (r+3, 76), (32.5, 152), (22, 148), (21.5, 140), (r-10, 74), (r-13, 67.5), (10, 59.8), (-6.5, 59.8)]
    def __init__(s):
        super().__init__(file="road-bike", title="Road Bike", sub="1:5 paper bike with turning wheels, fork and cranks, for adults", accent=BLUE, packing=(1.6, 1.6), order=ORDER)
        s.win1, s.win2 = windows(s.front), windows(s.rear); s.art1, s.art2 = wheelart(s.front, False), wheelart(s.rear, True)
        s.paintwork = [("side", dict(pts=[(-120, 100), (-120, 200), (-60, 200), (-66, 130)], fill=NAVY)), ("side", dict(pts=[(-66, 130), (-60, 200), (-56, 200), (-62, 125)], fill=SUN)), ("side", dict(pts=R(10, 158, 60, 200), fill=BLACK))]
        s.bandwork = {1: [("front", dict(pts=R(-99, 130, 99, 200), fill=NAVY))], 2: [("front", dict(pts=R(-99, 158, 99, 200), fill=BLACK))], 3: [("back", dict(pts=R(-99, 158, 99, 200), fill=BLACK))]}
        s.staywork = [("side", dict(pts=[(-6, 58), (4, 58), (84, 73), (84, 74.3), (-6, 59.4)], fill=BLACK))]; s.forkwork = []
        s.saddlework = [("top", dict(pts=R(-99, -1, 99, 1), fill=GREY2))]
    def cockpit(s):
        a, b = s.stemtop-s.stemh, s.stemtop; m = (a+b)/2; at = lambda x, y, z: s.loc(x, y, z)
        s.extrude("N", "Stem", [(7, a), (7, b), (-25, b), (-28.5, b-4), (-28.5, a+4), (-25, a)], -HW, HW, BLACK, "steer", (), [(s.loc(0, 0, w), HOLE) for w in (a, b)]+[(s.loc(-22, q, m), HOLE) for q in (-HW, HW)], at=at)
        c = s.loc(-22, 0, m); X, Z = c[0], c[2]; y0, y1 = 35.6, 42.2
        s.tube("X5", "Handlebar", c-V(0, y1+.5, 0), c+V(0, y1+.5, 0), D, 76, "steer", h=3., colour=BLACK)
        path = LineString([(0, 0), (-15, -1), (-20, -9), (-16, -20), (-3, -24.5), (11, -24.5)]).buffer(3.4, cap_style=2, join_style=2)
        s.grips("D", "Drop and hood", [path, Polygon([(-9, 2.4), (-22, 9.5), (-27.5, 6), (-22, -5)])], [(-19, 4), (-25, 5), (-27, -3), (-27, -15), (-25, -15), (-24.6, -4)], X, Z, y0, y1)

ORDER = "Z T W1L W2L W1R FL X5 W2R DRa G FR B1 X4 G2 V SLa PR SLb SRb SL1 BW DL2 B2 SR1 B3 PL X3 X1 Y1A R1 SL2 X2 Y1C EL H1R ER BV UR K1L N Y2A DR1 Y2B SL3 R2 K1R SR3 DLa Y2C SR2 DLb DRb Y1B K2L K2R DR2 H1L C5R H2L DL1 H2R H3L C5L C2 C1 UL SRa".split()
def build(): return Road().build()
if __name__ == "__main__":
    s = build(); s.guide("34 cm long, 20 cm high on its stand and 9 cm wide.", ("X5", "N"), "Push the handlebar X5 through the stem N until it sticks out equally far on both sides, and glue it. Glue the two bands of each drop D between its faces a and b. Put the drops on the ends of X5, hoods forward. Fold the flaps of X5 open on the outside, glue them and glue the caps C5 on. Glue the levers U on the hoods, on the outline."); s.main(HERE)
