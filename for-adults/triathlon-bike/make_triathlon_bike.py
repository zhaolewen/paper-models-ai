# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Triathlon bike, 1:5, own generic design, of 160 g paper only; the wheels, the fork and the cranks turn. Run: uv run make_triathlon_bike.py
Construction: see shared/bike.py. This one has deep tubes, a disc wheel, a three-spoke wheel and aero bars."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from bike import *

PALE, INKY, FIRE = "#E8ECEF", "#20252B", "#E4572E"
class Tri(Bike):
    head, rake, front, rear, headtube, stemh = 72.5, 9., -118., 81., (83.6, 103.6), 12.
    main_colour, second, rim = PALE, INKY, INKY
    bands = ((0, 1, 2, 3, 4, 5), (5, 6, 7, 8), (8, 9, 10, 11, 12)); lift, rest, basex = 8., 58., (-74, 22)
    def shape(s, xz):
        w0, w1 = s.headtube; ang = math.radians(78); u = P2(math.cos(ang), math.sin(ang)); axis = (P2(0, BBZ), u); fr, bk = shift(axis, 7), shift(axis, -11)
        hb, hf, ht, hk = xz(14.5, w0), xz(-6.5, w0), xz(-6.5, w1), xz(6.5, w1); b = (-10., 45.5); flat = line((0, 186), (1, 186)); pf, pb = meet(fr, flat), meet(bk, flat); s.post = ((pf[0]+pb[0])/2-2, 186)
        top = line(hk, (20, hk[1]-6)); down = line(b, hb)
        return [(6.6, 45.5), b, hb, hf, ht, hk, meet(top, fr), pf, pb, meet(bk, line((0, 121), (1, 121))), (18, 100), (9.6, 76)], [meet(shift(down, -17), fr), meet(shift(down, -17), shift(top, -10)), meet(shift(top, -10), fr)]
    @property
    def stays(s):
        r = s.rear; return [(-6.5, 48.2), (6.2, 48.2), (r+1, 59.5), (r+7.5, 64), (r+7.5, 73), (r+3, 76), (32, 131), (19, 131), (17, 121), (r-10, 73.5), (r-13, 67.5), (8, 60), (-6.5, 60)]
    def __init__(s):
        super().__init__(file="triathlon-bike", title="Triathlon Bike", sub="1:5 paper bike with turning wheels, fork and cranks, for adults", accent="#C23F1B", packing=(1.6, 1.6), order=ORDER)
        a = lambda cx, r: [("side", dict(pts=disc(cx, RW, 62.5, 60), fill=INKY)), ("side", dict(pts=disc(cx, RW, r, 60), w=.6, stroke=FIRE)), ("side", dict(pts=disc(cx, RW, 14), fill=STEEL))]
        s.win1, s.win2 = windows(s.front, 3, 17, 46, 8.5), []; r = s.rear; s.art1 = a(s.front, 60)
        s.art2 = a(r, 60)[:2]+[("side", dict(pts=[(r+q*math.cos(t), RW+q*math.sin(t)) for q, t in [(q, math.radians(v+w)) for q, v in ((24, 0), (57, 8), (57, 40), (24, 48))]], fill=c)) for w in (20, 140, 260) for c in (FIRE,)]+[("side", dict(pts=disc(r, RW, 14), fill=STEEL))]+[("right", dict(pts=disc(r, RW, q), fill=c)) for q, c in ((13, GREY2), (11, STEEL), (9.5, GREY2))]
        s.paintwork = [("side", dict(pts=[(-70, 60), (-52, 60), (-20, 200), (-120, 200), (-120, 120)], fill=INKY)), ("side", dict(pts=[(-52, 60), (-47, 60), (-15, 200), (-20, 200)], fill=FIRE)), ("side", dict(pts=R(5, 158, 70, 200), fill=INKY)), ("side", dict(pts=R(5, 154, 70, 158), fill=FIRE))]
        s.bandwork = {1: [("front", dict(pts=R(-99, 110, 99, 200), fill=INKY))], 2: [("front", dict(pts=R(-99, 158, 99, 200), fill=INKY)), ("top", dict(pts=R(-99, -99, -26, 99), fill=INKY))], 3: [("back", dict(pts=R(-99, 158, 99, 200), fill=INKY))]}
        s.staywork = [("side", dict(pts=[(-6, 58), (4, 58), (81, 73), (81, 74.3), (-6, 59.4)], fill=BLACK))]; s.forkwork = [(v, dict(pts=R(-120, 100, -60, 104), fill=FIRE)) for v in ("left", "right")]
        s.saddlework = [("top", dict(pts=R(-99, -1, 99, 1), fill=FIRE))]; s.morenames = [("J A", "block and pads of the aero bars")]
    def cockpit(s):
        a, b = s.stemtop-s.stemh, s.stemtop; m = (a+b)/2; at = lambda x, y, z: s.loc(x, y, z)
        s.extrude("N", "Stem", [(7, a), (7, b), (-29, b), (-29, a+3), (-26, a)], -HW, HW, BLACK, "steer", (), [(s.loc(0, 0, w), HOLE) for w in (a, b)]+[(s.loc(-21, q, m), HOLE) for q in (-HW, HW)], at=at)
        c = s.loc(-21, 0, m); X, Z = c[0], c[2]; y0, y1 = 33.6, 40.2
        s.tube("X5", "Base bar", c-V(0, y1+.5, 0), c+V(0, y1+.5, 0), D, 76, "steer", h=3., colour=BLACK)
        path = LineString([(0, 0), (-16, -4), (-30, -1), (-37, 5)]).buffer(3.4, cap_style=2, join_style=2)
        s.grips("D", "Grip", [path], [(-27, 0), (-33, 1), (-39, -4), (-42, -12), (-40, -13), (-35, -5)], X, Z, y0, y1)
        s.extrude("J", "Block of the aero bars", R(-29, b+.2, -11, b+13), -16.5, 16.5, INKY, "steer", (), [(s.loc(u, q, b+6.6), HOLE) for u in (-29, -11) for q in (-9.5, 9.5)], at=at)
        for i, q in ((6, -9.5), (7, 9.5)): s.tube(f"X{i}", f"Aero bar, {('right', 'left')[q < 0]}", s.loc(-10.8, q, b+6.6), s.loc(-78, q, b+6.6), D, 76, "steer", h=3., colour=BLACK); s.show[f"X{i}"] = s.show[f"X{i}1"]
        for q, L in ((-1, "L"), (1, "R")): s.extrude("A"+L, f"Arm pad, {('right', 'left')[q < 0]}", R(-27, b+13.2, -7, b+17), *sorted((q*3, q*19)), FIRE, "steer", at=at, h=3.)
        s.place(("J", "N"), ("AL", "J"), ("AR", "J"))

ORDER = "Z W2R W1L FL W1R X5 T R1 FR G X6 X7 B1 G2 AR BV N X4 V J B3 B2 Y2A DRa SLb C1 SRa SRb C5R EL ER PL PR X1 X2 X3 SLa W2L SL1 R2 BW SR1 Y1A H3L Y1C SR3 Y2C H2L DL1 DL2 Y2B K1R DR1 DR2 SL3 C5L SR2 SL2 K2R DLb DRb Y1B H1R K1L H1L DLa AL H2R C2 K2L UR UL".split()
def build(): return Tri().build()
if __name__ == "__main__":
    s = build(); aero = ["X6", "X7", "J", "AL", "AR"]
    s.guide("34 cm long, 22 cm high on its stand and 8 cm wide.", ("X5", "N"), "Push the base bar X5 through the stem N until it sticks out equally far on both sides, and glue it. Glue the two bands of each grip D between its faces a and b. Put the grips on the ends of X5, pointing forward. Fold the flaps of X5 open on the outside, glue them and glue the caps C5 on. Glue the levers U on the grips, on the outline.",
        [("Aero bars", aero, s.items(aero, ["N", "X5"]+[k for k in s.pieces if k[0] == "D"], {"AL": (0, 0, 16), "AR": (0, 0, 16), "X6": (22, 0, -7), "X7": (22, 0, -7)}), (55, 26), "Glue the block J and push the two aero bars X6 and X7 through it from behind. Fold their flaps open at the back and glue them on J. Fold the flaps at the front in, over each other, to close the bars. Glue the block on the stem and the pads A on top of the block.")]); s.main(HERE)
