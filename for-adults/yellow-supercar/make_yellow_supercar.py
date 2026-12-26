# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Yellow 2000s supercar, inspired by the Lamborghini Gallardo, 1:18, of 160 g paper only. Run: uv run make_yellow_supercar.py   Shapes in mm at 1:20, see shared/car.py."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from car import *

YEL, GLASS, GREY, BLACK, LAMP = "#F5B81C", "#2F3A44", "#8D949B", "#1E2023", "#E3EAEE"
fl = lambda v, p, c: (v, dict(pts=p, fill=c)); ln = lambda v, *p, w=.15, c=INK: (v, dict(pts=list(p), closed=False, w=w, stroke=c))
both = lambda v, p, c: [fl(v, p, c), fl(v, [(x, -y) for x, y in p], c)]
mir = lambda v, p, c: [fl(v, p, c), fl(v, [(-y, z) for y, z in p], c)]
side = [fl("side", [(66, 5), (150, 5), (150, 7.6), (66, 8.4)], BLACK), ("side", dict(pts=[(70, 38.8), (66, 30), (66, 12), (69, 10), (126, 10), (131, 13.5), (143, 34), (141, 40)], closed=False)),
    fl("side", [(152, 36), (146, 35), (133, 12.5), (140, 13)], BLACK), ln("side", (64, 25), (100, 22), (133, 20), w=.2), ln("side", (152, 36), (212, 33), w=.2), fl("side", R(127, 29.5, 134, 31), BLACK),
    fl("side", [(207, 28.5), (215, 28.5), (215, 37), (204, 37)], "#C9291F"), fl("side", [(203, 16), (216, 16), (216, 8), (207, 8)], BLACK), fl("side", R(66.5, 26.5, 70, 28), "#F39A2B")]
glass = [fl("side", [(76, 42.2), (104, 54.8), (118, 56.2), (118, 40.6), (100, 40)], GLASS), fl("side", [(120, 40.8), (120, 56), (138, 52.8), (154, 43)], GLASS), fl("side", [(158, 43.2), (155, 46.4), (170, 45.7), (178, 43)], BLACK)]
top = [fl("top", [(60, -41), (60, 41), (104.5, 24.5), (104.5, -24.5)], GLASS), ln("top", (63, -28), (68, 6), w=.7, c=BLACK), ln("top", (106, -27), (106, 27)), ln("top", (140, -29), (140, 29)), fl("top", [(142, -23), (142, 23), (163, 25), (163, -25)], GLASS)]
top += [fl("top", [(x, -25.5), (x, 25.5), (x+3.6, 26), (x+3.6, -26)], BLACK) for x in (167, 173, 179, 185)] + both("top", [(143, 25.5), (189, 30), (189, 34), (143, 27)], None)
top += both("top", [(9, 25), (13.5, 37), (29, 41.5), (25, 35)], BLACK) + both("top", [(11.5, 27.5), (15, 35.5), (21, 37.5), (18, 32)], LAMP) + [ln("top", (6, s*13), (30, s*16), (57, s*30)) for s in (1, -1)]
top += [ln("top", (197, -36), (197, 36))]
nose = mir("front", [(9, 7.6), (39, 7.2), (43, 17), (37, 17.4), (14, 13)], BLACK) + [ln("front", (s*a, 7.5), (s*(a+3), 15.4), w=.25, c=GREY) for s in (1, -1) for a in (16, 21, 26, 31, 36)] + [fl("front", [(-8, 5), (8, 5), (6, 8.4), (-6, 8.4)], BLACK), fl("front", R(-10, 10, 10, 14.5), "#F7F7F4")]
back = [fl("back", [(-24, 28.5), (24, 28.5), (25, 36.5), (-25, 36.5)], BLACK), fl("back", [(-46, 5), (46, 5), (44, 17), (24, 17), (20, 13), (-20, 13), (-24, 17), (-44, 17)], BLACK), fl("back", R(-11, 18.5, 11, 24.5), "#F7F7F4"), ln("back", (-45, 26.5), (45, 26.5))]
back += [ln("back", (y, 28.5), (y+3, 36.5), w=.2, c=GREY) for y in range(-22, 20, 4)] + mir("back", [(25, 28.5), (46, 28.5), (45, 37), (26, 36.5)], "#C9291F") + mir("back", [(33, 30.5), (40, 30.5), (39.5, 34.8), (33.5, 34.6)], "#F6D7CF")
for y in (27.5, 35): back += mir("back", disc(y, 12.6, 3.1), GREY)+mir("back", disc(y, 12.6, 2.2), BLACK)
def rim(x, r):
    a = [dict(pts=disc(x, r, r-3.2), fill="#AEB5BB")]
    for i in range(5):
        t = 2*math.pi*i/5+math.pi/2; a.append(dict(pts=disc(x+8*math.cos(t), r+8*math.sin(t), 3.3, 5+15), fill=BLACK)); u = t+math.pi/5; p = lambda d, w: (x+d*math.cos(u)-w*math.sin(u), r+d*math.sin(u)+w*math.cos(u)); a.append(dict(pts=[p(6, 0), p(12, 1.5), p(12, -1.5)], fill=BLACK))
    return a+[dict(pts=disc(x, r, 2.4), fill=BLACK)]

SPEC = dict(file="yellow-supercar", title="Yellow Supercar", inspired="Inspired by the Lamborghini Gallardo. Not made or approved by Lamborghini.", colour=YEL, accent="#A87400", size="24 cm long, 10.5 cm wide, 6.5 cm tall.",
    half=47.5, tumble=.09, join=25, screen=58, rise=194, tailtop=(211, 38.5), tailbot=(215, 9),
    prof=[(3, 17.5), (20, 28), (34, 34.4), (58, 40), (106, 57), (122, 58.2), (140, 54.5), (192, 43.5), (210.824, 39.8)],
    nose=[(3, 0), (6, 27), (12, 39), (20, 44)], noseb=[(0, 0), (3, 28), (10, 41), (20, 46.5)],
    top=[(106, 27), (122, 28), (140, 29.5), (192, 37), (210.824, 38)], shoulder=[(58, 40), (106, 38.2), (122, 38.8), (140, 40), (192, 40.8), (211, 38.5)],
    fin=[], wing=[], arch=[(45, 16.2, 17.3), (172, 16.5, 17.8)], wheel=[(45, 16.2, 11.5, 45.2), (172, 16.5, 14.5, 45.2)], frames=(106, 140), mirror=(82, 86.5, 40.6, 44, 6.5),
    art=dict(S=side, E=glass, T=top, N=nose, B=back, M=[fl("back", R(-99, 0, 99, 99), "#C6D6DE")], C=[]), rim=rim, plates=dict(B=[(0, 213, 19.7, "PAPER", 9)], N=[]))
if __name__ == "__main__": Car(SPEC).main(HERE, "Q2 A1L Y1L C T X2 B I2R Y2R I1R L2L L1R R2 O2L SL N R1 X1 SR O2R ER A2R A1R Y2L L2R MR O1R Y1R Q1 ML I2L O1L EL A2L I1L L1L".split(), 1.2)
