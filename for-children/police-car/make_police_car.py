# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Police car for children, with rolling wheels. Of 160 g paper only. Run: uv run make_police_car.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from rescue import *
def build():
    art = [fl(v, R(-60, 5, 60, 23), BLUE) for v in ("side",)]+[fl(v, R(-60, 5, 60, 13), BLUE) for v in ("front", "back")]+[("side", dict(pts=[(-19, 28), (-9.5, 41), (3, 41), (3, 28)], fill=SKY)), ("side", dict(pts=[(6, 28), (6, 41), (20.5, 41), (30.5, 28)], fill=SKY)), ("side", dict(pts=R(-17, 9, 4.5, 26.5), w=.4)), ("side", dict(pts=R(4.5, 9, 17, 26.5), w=.4)), fl("side", R(-1, 23.8, 3, 25), DARK), fl("side", R(7, 23.8, 11, 25), DARK)]
    art += [fl("front", R(-17, 28, 17, 42), SKY)]+bear("front", 0, 34.5, 5.6)+mir("front", disc(14.5, 17.5, 3), YEL)+[ln("front", (-8, z), (8, z), w=.5) for z in (16, 18.5)]+[fl("back", R(-16, 29.5, 16, 41.5), SKY)]+mir("back", R(12, 15, 18, 20), RED)+[fl("back", R(-7, 15, 7, 20), YEL)]+lettering("POLICE", 0, 14.2, 5.6, WHITE, .9)
    s = vehicle("police-car", "Police Car", "A paper car that rolls, for children", "#2A5F9E", WHITE, [(-50, 6), (-50, 21), (-25, 26), (-12, 44), (22, 44), (35, 27), (50, 24), (50, 6)], (-31, 31), art, ORDER)
    s.block("P", "Blue lights", (boxsec(-1, 9, -16, 16, 44.2), boxsec(0, 8, -15, 15, 51)), BLUE, "body", [fl(v, R(-5, 40, 5, 60), WHITE) for v in ("front", "back")], h=4.5)
    s.place(("P", "A")); return s
ORDER = "W1L A W1R X1 P X2 W2R W2L".split()
def last(I, ev): return ("Blue lights", ["P"], I(["P"], [k for k in ev if k != "P"], {"P": (0, 0, 12)}), (35, 18), "Fold the blue lights into a small box and glue it. Glue the box on the roof, on the outline. Now the police car is ready to help!")
if __name__ == "__main__": s = build(); words(s, "10 cm long, 5 cm high and 5 cm wide.", "All the wheels roll.", lambda I, ev: [], last); s.main(HERE)
