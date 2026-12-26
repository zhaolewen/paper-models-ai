# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Ambulance for children: it rolls and the back door opens. Of 160 g paper only. Run: uv run make_ambulance.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from rescue import *
GREEN = "#3FA07A"
heart = lambda y, z, r: [(y+r*16*math.sin(t)**3/16, z+r*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in np.arange(40)*math.pi/20]
def build():
    art = [fl(v, R(-60, 5, 60, 11), GREEN) for v in ("side", "front", "back")]+[fl("side", R(-60, 25.5, 60, 28.5), YEL)]+[("side", dict(pts=[(-37, 31), (-30.5, 46), (-23, 46), (-23, 31)], fill=SKY)), ("side", dict(pts=[(-39.5, 29.2), (-31, 48), (-21.5, 48), (-21.5, 12), (-39.5, 12)], w=.4)), fl("side", heart(37, 38, 5.6), RED)]+lettering("AMBULANCE", 5.2, 35, 5.6, GREEN, .8)
    art += [fl("front", R(-17, 32, 17, 47.5), SKY)]+bear("front", 0, 39, 6)+mir("front", disc(14.5, 18, 3.4), YEL)+[ln("front", (-8, z), (8, z), w=.5) for z in (14, 17, 20)]
    art += [fl("back", R(-15, 13, 15, 45), SKY)]+[fl("back", R(-12, 15, 12, 24), CREAM), fl("back", R(-12, 24, 12, 27), WHITE)]+bear("back", 0, 33, 6.4)+[fl("back", R(-3, 36.6, 3, 38.4), WHITE)]+mir("back", R(16.8, 13, 19.8, 20), RED)
    s = vehicle("ambulance", "Ambulance", "It rolls and its back door opens, for children", "#2E7D5E", WHITE, [(-46, 6), (-46, 23), (-39, 29), (-30, 50), (46, 50), (46, 6)], (-29, 29), art, ORDER)
    s.joints["door"] = ("z", 46.3, 16); s.chains["door"] = ["door"]; s.pose = {}
    s.plate("T", "Back door", [(46.3, 16, 12.5), (46.3, 16, 45.5), (46.3, -16, 45.5), (46.3, -16, 12.5)], (1, 0, 0), 2, WHITE, "door", 0, [fl("back", R(-16, 12, 16, 17), GREEN), fl("back", heart(0, 34, 7), RED), fl("back", disc(-12.5, 25, 1.6, 20), DARK)])
    s.block("P", "Blue lights", (boxsec(-27, -18, -15, 15, 50.2), boxsec(-26, -19, -14, 14, 56.5)), BLUE, "body", [], h=4.5)
    s.place(("P", "A")); return s
ORDER = "A X1 W2R T X2 P W2L W1R W1L".split()
def last(I, ev): return ("Lights and back door", ["P", "T"], I(["P", "T"], [k for k in ev if k not in "PT"], {"P": (0, 0, 10)}, dict(door=70)), (145, 20), "Glue the blue lights on the roof. Fold the door double and glue it. Glue only its flap on the back of the body, next to the picture. Open the door: who is getting better inside?")
if __name__ == "__main__":
    s = build(); words(s, "10 cm long, 6 cm high and 5 cm wide.", "The wheels roll and the back door opens. Who is inside?", lambda I, ev: [], last)
    s.cover[1] = (s.items(list(s.pieces), pose=dict(door=65)), (145, 16), (188, 16, 98, 74)); s.main(HERE)
