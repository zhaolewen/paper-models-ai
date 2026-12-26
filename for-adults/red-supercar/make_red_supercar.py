# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Red 1980s supercar, inspired by the Ferrari F40, 1:18, of 160 g paper only. Run: uv run make_red_supercar.py   Shapes in mm at 1:20, see shared/car.py."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from car import *

RED, GLASS, GREY, BLACK, LAMP = "#D8231F", "#33424E", "#8D949B", "#1E2023", "#E9EEF0"
fl = lambda v, p, c: (v, dict(pts=p, fill=c)); ln = lambda v, *p, w=.15, c=INK: (v, dict(pts=list(p), closed=False, w=w, stroke=c))
both = lambda v, p, c: [fl(v, p, c), fl(v, [(x, -y) for x, y in p], c)]          # top view, left and right
mir = lambda v, p, c: [fl(v, p, c), fl(v, [(-y, z) for y, z in p], c)]            # front or back view
side = [ln("side", (18, 17.5), (32, 20.5), (216, 23), w=.6, c=BLACK), ("side", dict(pts=[(80, 38.4), (78, 11), (81, 8.5), (118, 8.5), (128, 22), (133, 39.8)], closed=False)),
    fl("side", [(125, 20.2), (147, 20.5), (147, 13), (134, 15)], BLACK), fl("side", [(136, 38.5), (143, 39), (145, 30), (140, 29.5)], BLACK), fl("side", [(72.5, 26), (75, 27), (75, 10), (72.5, 10)], BLACK),
    fl("side", R(119, 27, 124, 28.6), BLACK), ln("side", (199, 23.5), (199, 41))]
side += [fl("side", [(x, 26), (x+1.5, 26), (x+1, 37), (x-.5, 37)], BLACK) for x in (202, 205, 208, 211)]
glass = [fl("side", [(80, 41.3), (102, 52), (121, 53.4), (131, 42)], GLASS), fl("side", [(134, 42.2), (125, 53.2), (143, 51.2), (160, 43.2)], GLASS), fl("side", [(163, 43.6), (171, 45.7), (180, 44.6), (176, 43)], BLACK)]
top = [fl("top", [(64.5, -41), (64.5, 41), (98.5, 25.5), (98.5, -25.5)], GLASS), ln("top", (67, -30), (72, 4), w=.7, c=BLACK), ln("top", (67, 0), (72, 32), w=.7, c=BLACK), ln("top", (100, -29), (100, 29)), ln("top", (146, -32), (146, 32))]
top += both("top", [(32, 13.5), (43, 9.5), (43, 17.5)], BLACK) + both("top", [(7, 27), (19.5, 26), (19.5, 39), (12, 38)], LAMP) + both("top", [(8.5, 28.5), (13, 28), (13, 36.5), (12, 36.5)], "#F2B04A") + both("top", R(22, 26, 35, 39), None)
top += [ln("top", (4, s*23), (61, s*23)) for s in (1, -1)] + [fl("top", [(149, -27), (149, 27), (194, 33), (194, -33)], "#B9C2C8")]
top += [fl("top", [(x, s*3), (x+3.4, s*3), (x+4.6, s*24), (x+1.2, s*24)], BLACK) for x in (152, 159, 166, 173, 180) for s in (1, -1)] + [fl("top", R(188, -10, 191.5, 10), BLACK)]
nose = [fl("front", R(-49, 5, 49, 7.4), BLACK), fl("front", [(-22, 8.6), (22, 8.6), (25, 13.4), (-25, 13.4)], BLACK)] + mir("front", [(29, 9), (38, 9.5), (39, 13.6), (29, 13.4)], BLACK) + [ln("front", (-49, 15), (49, 15), w=.6, c=BLACK)] + mir("front", [(41, 15.8), (46, 17), (46, 19.5), (41, 18.2)], "#F39A2B")
back = [fl("back", [(-41, 25), (41, 25), (39, 38.5), (-39, 38.5)], BLACK), ln("back", (-47, 22.6), (47, 22.6), w=.6, c=BLACK), fl("back", R(-10, 28.5, 10, 35), "#F7F7F4"), fl("back", [(-14, 11), (14, 11), (11, 19), (-11, 19)], BLACK), ln("back", (-46, 13), (-16, 13)), ln("back", (16, 13), (46, 13))]
for y, c in ((21.5, "#E8412F"), (32, "#F39A2B")): back += mir("back", disc(y, 31.7, 4.4), GREY)+mir("back", disc(y, 31.7, 3.6), c)
back += [fl("back", disc(y, 15, 2.4), GREY) for y in (-6, 0, 6)] + [fl("back", disc(y, 15, 1.6), BLACK) for y in (-6, 0, 6)] + mir("back", R(30, 16, 37, 19), "#E8412F")
def rim(x, r):
    q = r-4.6; a = [dict(pts=disc(x, r, r-3.7), fill="#C9CED2"), dict(pts=disc(x, r, q), fill=BLACK)]
    for i in range(5):
        t = 2*math.pi*i/5+math.pi/2; p = lambda d, w: (x+d*math.cos(t)-w*math.sin(t), r+d*math.sin(t)+w*math.cos(t)); a.append(dict(pts=[p(0, 2.6), p(q, 1.9), p(q, -1.9), p(0, -2.6)], fill="#C9CED2", stroke=None))
    return a+[dict(pts=disc(x, r, 3.6), fill="#C9CED2", stroke=None), dict(pts=disc(x, r, 1.7), fill=GREY)]

SPEC = dict(lock=True, file="red-supercar", title="Red Supercar", inspired="Inspired by the Ferrari F40. Not made or approved by Ferrari.", colour=RED, accent=RED, size="24 cm long, 11 cm wide, 6 cm tall.",
    half=49.2, tumble=.08, join=32, screen=62, rise=196, tailtop=(216, 41), tailbot=(216, 10),
    prof=[(2.5, 17), (18, 26), (37, 34), (62, 38), (100, 54), (124, 56), (146, 53.2), (198, 43), (216, 42)],
    nose=[(2.5, 0), (3.5, 28), (8.5, 40), (18, 45.8)], noseb=[(0, 0), (1, 28.5), (7, 41.5), (18, 47.6)],
    top=[(100, 29), (124, 30.5), (146, 32), (198, 38), (216, 38.5)], shoulder=[(62, 38), (100, 38.5), (124, 39.5), (146, 40.3), (198, 41), (216, 41)],
    fin=[(217.5, 54.5), (202, 54.5), (198, 41)], wing=[(205, 52.4), (207.5, 54.2), (217, 53.4), (217, 52.4), (207.5, 51.4)],
    arch=[(52, 15.7, 17.), (174.5, 16.7, 18.2)], wheel=[(52, 15.7, 11.5, 47), (174.5, 16.7, 15.5, 47)], frames=(100, 146), mirror=(86, 91, 42, 46, 6),
    art=dict(S=side, E=glass, T=top, N=nose, B=back, M=[fl("back", R(-99, 0, 99, 99), "#C6D6DE")], C=[]), rim=rim, plates=dict(B=[(0, 216, 30.2, "PAPER", 9)]))
if __name__ == "__main__": Car(SPEC).main(HERE, "X1 C I2L Y1R SL N A2R R2 R1 I2R Q2 T ML X2 L2L O1R A2L EL L1L G L1R SR Q1 Y2R A1R A1L VR O2L O2R B I1L O1L I1R Y1L ER Y2L L2R VL MR".split(), 1.2)
