# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Red double-decker bus for children: it rolls, and the roof comes off. Of 160 g paper only. Run: uv run make_little_red_bus.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from rescue import *
from monument import Monument
L, Z1, Z2 = 54, 40, 72                                    # half length, top of the lower and of the upper deck
def build():
    door = R(33, 9, 51, 36)
    art = [fl(v, R(-60, 37.4, 60, 41), CREAM) for v in ("side", "front", "back")]+[("side", dict(pts=R(x, 27.5, x+21, 35), fill=SKY)) for x in (-49, -24, 1)]+[("right", dict(pts=R(26, 27.5, 49, 35), fill=SKY))]
    art += [("left", dict(pts=door, fill=DARK)), ("left", ln("left", (48, 9), (48, 36), w=1.3, c=YEL)[1]), fl("left", R(33, 6, 54, 9), GREY2)]+bear("left", 39.5, 20, 5)
    art += [("front", dict(pts=R(2.5, 20, 18, 35), fill=SKY)), ("front", dict(pts=R(-14, 10, -3, 31), fill=GREY2)), fl("front", R(-60, 6, 60, 8.6), WHITE)]+[ln("front", (y, 11), (y, 30), w=.5, c=DARK) for y in (-12, -10, -8, -5.5)]+bear("front", 10, 26, 5)+[fl("front", disc(y, 14, 3), YEL) for y in (-17.6, 14)]
    art += [("back", dict(pts=R(-19, 9, 0, 37), fill=DARK)), ln("back", (-16, 9), (-16, 37), w=1.3, c=YEL), fl("back", R(-21, 6, 0, 9), GREY2), fl("back", disc(16, 14, 2.6), YEL), ("back", dict(pts=R(5, 22, 17, 34), fill=SKY))]
    ab = tuple([(x, -W, 6), (x, W, 6), (x, W, Z1), (x, -W, Z1)] for x in (-L, L))
    s = vehicle("little-red-bus", "Little Red Bus", "A double-decker that rolls, for children", "#B9352B", RED, [(-L, 6), (-L, Z1), (L, Z1), (L, 6)], (-32, 16), art, ORDER, Monument, ab)
    s.inspired = "Inspired by the red double-decker buses of London. Not made or approved by their owner."
    up = [("side", dict(pts=R(x, 50, x+22, 62), fill=SKY)) for x in (-50, -24.7, .7, 26)]+[("front", dict(pts=R(y, 50, y+17.5, 62), fill=SKY)) for y in (-18.5, 1)]+[("back", dict(pts=R(-15, 50, 15, 62), fill=SKY))]
    up += [fl("front", R(-12, 42, 12, 48.4), DARK)]+write("front", "7 PARK", 0, 43.4, 3.6, YEL, .6)+[a for v in ("left", "right") for a in write(v, "RED BUS", 0, 42.6, 4.6, YEL, .9)]
    for v, x in (("left", -14), ("left", 37), ("right", -39), ("right", 11.5)): up += bear(v, x, 55, 5)
    s.cover_box("B", "Upper deck", (-L, L, -W, W), Z1+.2, (-L, L, -W, W), Z2, RED, up, flaps=5, corner=6)
    e = .7; s.cover_box("C", "Roof", (-L-e, L+e, -W-e, W+e), Z2+.3, (-L-e, L+e, -W-e, W+e), Z2-7, RED, [fl("top", R(-44, -12, 44, 12), CREAM)], corner=5)
    seat = lambda x: [("front", dict(pts=R(-20, 40, 20, 53), fill=BLUE)), ("back", dict(pts=R(-20, 40, 20, 57), fill=BLUE))]+bear("front", -8.5, 58, 6)+bear("front", 8.5, 58, 6)+[fl("back", disc(y+d*4.5, 62.5, 2.3, 16), BROWN) for y in (-8.5, 8.5) for d in (-1, 1)]+[fl("back", disc(y, 58, 6), BROWN) for y in (-8.5, 8.5)]+[("back", dict(pts=R(-20, 40, 20, 55), fill=BLUE))]
    for i, x in enumerate((-28, 0, 28), 1):
        s.plate(f"P{i}", f"Bears {i}", [(x, -17, Z1+.5), (x, 17, Z1+.5), (x, 17, 67), (x, -17, 67)], (-1, 0, 0), 2, SKY, "body", 0, seat(x))
    s.pose = {}; return s
ORDER = []
BEARS = ["P1", "P2", "P3"]
def last(I, ev): return ("Upper deck", ["B"], I(["B"], ["A", "X1", "X2"]+WHEELS, {"B": (0, 0, 16)}), (35, 24), "Fold the four sides up and glue the corners. Fold the long flaps at the top to the inside and glue them flat: that makes a strong edge. Glue the upper deck on the bus. The number 7 goes to the front.")
def extra(I, ev): return [("Bears and roof", BEARS+["C"], I(BEARS+["C"], ["A", "B", "X1", "X2"]+WHEELS, {"C": (0, 0, 40), **{k: (0, 0, 14) for k in BEARS}}), (35, 30), "Fold the bears double and glue them. Glue their flaps on the floor of the upper deck: one row at the front, one in the middle and one at the back. All bears look to the front. Glue the corners of the roof. The roof is a lid: put it on without glue. You can hide small things in the bus, too!")]
if __name__ == "__main__":
    s = build(); words(s, "11 cm long, 7 cm high and 5 cm wide.", "The wheels roll, and the roof comes off. Who sits upstairs?", extra, last)
    I = s.items; ev = list(s.pieces); s.cover = [(I(ev), (35, 16), (136, 90, 112, 90)), (I(ev, move={"C": (0, 0, 30)}), (215, 24), (194, 10, 92, 80))]
    a, b = s.steps[:2]; s.steps[:2] = [("Body and axles", a[1]+b[1], *b[2:4], "Glue the body: first the long side, then the two ends. Roll the tubes X1 and X2 round a pencil, the way the arrows point, with the printed side out. Glue the last turn. Push them through the holes, without glue: they must turn!")]; s.main(HERE)
