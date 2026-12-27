# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Fire engine for children: it rolls and the ladder turns. Of 160 g paper only. Run: uv run make_fire_engine.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from rescue import *
TX = 22
def build():
    art = [fl(v, R(-60, 25, 60, 28), YEL) for v in ("side", "front", "back")]+[("side", dict(pts=[(-42, 31), (-37.5, 46), (-28, 46), (-28, 31)], fill=SKY)), ("side", dict(pts=R(-25, 31, -14, 46), fill=SKY)), ("side", dict(pts=R(-26.5, 6, -12.5, 48), w=.4))]+[fl("side", R(x, 30, x+15, 47), GREY2) for x in (-8, 10, 28)]+[ln("side", (x, z), (x+15, z)) for x in (-8, 10, 28) for z in (34, 38, 42)]
    art += [fl("front", R(-18, 31, 18, 47), SKY)]+bear("front", 0, 38, 6.2)+mir("front", disc(14, 17, 3.6), YEL)+[ln("front", (-7, z), (7, z), w=.5) for z in (13, 16, 19)]+[fl("back", R(-14, 30, 14, 46), GREY2), ln("back", (-14, 38), (14, 38))]+mir("back", disc(15, 17, 3), YEL)+lettering("FIRE", 1, 14.5, 5.6, WHITE, 1)
    s = vehicle("fire-engine", "Fire Engine", "It rolls and its ladder turns, for children", "#B9352B", RED, [(-46, 6), (-46, 30), (-40, 50), (46, 50), (46, 6)], (-29, 29), art, ORDER)
    s.joints["turn"] = ("z", TX, 0); s.chains["ladder"] = ["turn"]; s.pose = dict(turn=38)
    s.block("E", "Turntable", (boxsec(TX-15, TX+15, -14, 14, 50.2), boxsec(TX-12, TX+12, -12, 12, 60)), GREY2, "body", [], [((TX, 0, 50.2), 9.), ((TX, 0, 60), 9.)], h=5)
    s.tube("X3", "Mast", (TX, 0, 50), (TX, 0, 62.6), D, 90, "body", h=5.5)
    s.plate("L", "Ladder", [(x, y, 60.6) for x, y in R(TX-84, -11, TX+13, 11)], (0, 0, 1), 0, YEL, "ladder", None, [ln("top", (TX-84, y), (TX-12, y), w=.6) for y in (-7.5, 7.5)]+[fl("top", R(TX-82+9*i, -7.5, TX-78+9*i, 7.5), WHITE) for i in range(8)], [((TX, 0, 60.6), 9.)])
    s.cap("C", "Ladder cap", (TX, 0, 63), (0, 0, 1), 11, RED, "body")
    s.block("P", "Blue lights", (boxsec(-37, -29, -15, 15, 50.2), boxsec(-37, -29, -15, 15, 56)), BLUE, "body", [], h=4.5)
    s.place(("E", "A"), ("P", "A")); return s
ORDER = "A X2 E C W1R L X1 X3 W2L P W2R W1L".split()
def last(I, ev): return ("Mast and turntable", ["E", "X3"], I(["E", "X31"]), (35, -26), "Look from below: push the last tube, the mast, up through the turntable. Fold the bottom flaps open like a flower and glue them flat under the box. Then glue the turntable on the roof, on the outline. Now the mast is locked.")
def extra(I, ev): return [("Ladder and lights", ["L", "C", "P"], I(["E", "X3", "L", "C", "P"], ["A", "X1", "X2"]+WHEELS, {"L": (0, 0, 10), "C": (0, 0, 24), "P": (0, 0, 8)}), (35, 24), "Fold the ladder double, glue it and slide it on the mast, without glue. Fold the top flaps open and glue the cap on them. Keep a small gap, so that the ladder turns. Glue the blue lights on the roof.")]
if __name__ == "__main__":
    s = build(); words(s, "10 cm long, 6 cm high and 5 cm wide.", "The wheels roll and the ladder turns all the way round.", extra, last)
    a, b = s.steps[:2]; s.steps[:2] = [("Body and axles", a[1]+b[1], *b[2:4], "Glue the body: first the long flap, then the two sides. The flap at the bottom of the side goes inside, onto the floor. Roll the tubes X1 and X2 round a pencil, the way the arrows point, with the printed side out. Glue the last turn. Push them through the holes, without glue: they must turn!")]; s.main(HERE)
