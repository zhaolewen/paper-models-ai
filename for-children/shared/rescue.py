"""Shared by the children's rescue vehicles: one folded body, two pencil tubes as axles, four double wheels."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "for-adults" / "shared"))
from robot import *

RED, BLUE, SKY, YEL, WHITE, BROWN, DARK, GREY2, CREAM = "#E3483C", "#2F6DB5", "#BFE4F2", "#FFD25E", "#FFFFFF", "#A9713F", "#33414E", "#C4CCD2", "#F3DDBE"
W, D, H, WR = 21., 8.4, 9.2, 12.                          # half width, tubes, holes, wheel radius
RIM = np.radians(281.25+np.linspace(0, 337.5, 61))        # a round wheel, with one short flat edge at the bottom where it is folded double

def bear(v, x, z, r, s=1):
    e = [fl(v, disc(x+d*r*.75, z+r*.75, r*.38, 16), BROWN) for d in (-1, 1)]
    return e+[fl(v, disc(x, z, r), BROWN)]+[fl(v, disc(x+d*r*.4, z+r*.15, r*.13, 12), DARK) for d in (-1, 1)]+[fl(v, disc(x, z-r*.3, r*.32, 16), CREAM), fl(v, disc(x, z-r*.2, r*.13, 12), DARK)]

def vehicle(file, title, sub, accent, colour, prof, axles, art, order, cls=Robot, ab=None):
    s = cls(file=file, title=title, sub=sub, accent=accent, packing=(3., 1.5), order=order); s.axles = axles
    s.joints, s.chains = {}, dict(body=[])
    arch = [fl("side", disc(x, WR, WR+2.5), DARK) for x in axles]
    s.block("A", "Body", ab or side(prof, -W, W), colour, "body", art+arch, [((x, g*W, WR), H) for x in axles for g in (-1, 1)], h=6)
    x0, x1 = (f(p[0] for p in prof if p[1] == prof[0][1]) for f in (min, max)); z = prof[0][1]       # the floor flap must not cover the holes: put it on the side wall
    for y in (-W, W) if s.covered() else ():
        try: s.swap_tab("A", (x0, y, z), (x1, y, z))
        except StopIteration: pass                    # this side is joined by a fold
    assert not s.covered(), s.covered()
    for i, x in enumerate(axles, 1):
        n = ("front", "back")[i-1]
        s.tube(f"X{i}", f"Axle, {n}", (x, -W-1.6, WR), (x, W+1.6, WR), D, 90, "body", h=5.5)
        for g, L in ((1, "R"), (-1, "L")):
            s.plate(f"W{i}{L}", f"Wheel, {n} {'right' if g > 0 else 'left'}", [(x+WR*math.cos(t), g*(W+2), WR+WR*math.sin(t)) for t in RIM], (0, g, 0), len(RIM)-1, DARK, "body", None, [fl("side", disc(x, WR, 7), GREY2), fl("side", disc(x, WR, 2.5, 20), DARK)]+[fl("side", disc(x+4.8*math.cos(t), WR+4.8*math.sin(t), .9, 12), DARK) for t in np.arange(5)*2*math.pi/5])
    return s
WHEELS = ["W1R", "W1L", "W2R", "W2L"]
def words(s, size, moves, extra, last):
    """cover, and four steps: body, axles, wheels, and the special step"""
    I = s.items; ev = list(s.pieces); pose = getattr(s, "pose", {})
    s.cover = [(I(ev, pose=pose), (35, 18), (108, 82, 112, 108)), (I(ev), (145, 16), (188, 16, 98, 74))]; s.names = []
    s.intro = lambda n, p, colour: [("Size", [size]), ("What moves", [moves]), ("You need", [f"{p} page{'s' if p > 1 else ''} of parts. Print every page once.", "Paper: A4 printing paper, 160 g, for all pages.", "Scissors, glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, and check the 5 cm line on each page."]+([] if colour else ["Colour the parts first, before you cut them out."])+["Ask an adult to cut the round holes with a craft knife, while the paper is still flat, and to snip between the small flaps of the tubes.", "Grey flaps get glue. A thin outline shows where a part goes."])]
    side_ = lambda k: 1 if k[-1] == "R" else -1
    s.steps = [
    ("Body", ["A"], I(["A"]), (35, 18), "Cut out the body and the round holes. Fold back along all the dashed lines. Glue the long flap first, and then the two sides. Hold each flap and count to twenty."),
    ("Axles", ["X1", "X2"], I(["X10", "X20"], ["A"], {"X10": (0, 34, 0), "X20": (0, 34, 0)}), (35, 18), "Roll both tubes round a pencil, the way the arrows point, with the printed side out. Glue the last turn and take out the pencil. Push the tubes through the holes. No glue on the body: they must turn!"),
    ("Wheels", WHEELS, I(WHEELS+["X1", "X2"], ["A"], {k: (0, 16*side_(k), 0) for k in WHEELS}), (35, 18), "Fold each wheel double and glue it: that makes it strong. Fold the flaps of the tubes open like a flower. Put glue on the outside of the flaps only, and press a wheel on them, exactly in the middle. Now it rolls!"),
    last(I, ev)]+extra(I, ev)
