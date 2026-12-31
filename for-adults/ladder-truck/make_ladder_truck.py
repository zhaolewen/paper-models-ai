# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Fire engine with a ladder that turns, lifts and slides out; about 1:40, own generic design, of 160 g paper. Run: uv run make_ladder_truck.py
Mm, x from the front to the back, y to the driver's right, z from the ground."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *

RED, DEEP, YEL, GLASS, DARK, STEEL, PALE, BLUE, WHITE = "#C8322B", "#A32720", "#F2C230", "#A9C9D6", "#2B2F33", "#9AA3AA", "#D5DADD", "#2F6DB5", "#FFFFFF"
D, H, PIN = 8.4, 9., 2.2                                  # pencil tubes, holes, toothpick holes
AXLES, WR, TX, PZ = (-88, 45, 73), 12.5, 72, 83           # wheel axles, wheel radius, turntable, pivot of the ladder
SLIDE = (0, 40, 80, 115); LIFT = (0, 20, 40, 60)          # positions of the ladder, in mm and degrees
def octa(z, r): return [(TX+r*math.cos(t), r*math.sin(t), z) for t in (np.arange(8)+.5)*math.pi/4]
def tubex(x0, x1, w, z0, z1): return tuple([(x, -w, z0), (x, w, z0), (x, w, z1), (x, -w, z1)] for x in (x0, x1))
def pin(a, d=13., h=9.3):                                 # where the toothpick carries the ladder at angle a
    t = math.radians(a); return TX-d*math.cos(t)-h*math.sin(t), PZ+d*math.sin(t)-h*math.cos(t)

def build():
    s = Robot(file="ladder-truck", title="Ladder Truck", sub="Fire engine with a ladder that turns, lifts and slides out, for adults", accent="#A32720", packing=(1.6, 2.), order=ORDER)
    s.joints = dict(turn=("z", TX, 0), lift=("y", TX, PZ), slide=("x", 0, 0)); s.chains = dict(body=[], table=["turn"], ladder=["lift", "turn"], inner=["slide", "lift", "turn"]); B = s.block
    # chassis, lockers and wheels
    B("F", "Chassis", tubex(-102.6, 115, 20, 6, 26.5), DARK, "body", [], [((x, y, WR), H) for x in AXLES for y in (-20, 20)])
    for i, x in enumerate(AXLES, 1):
        s.tube(f"X{i}", f"Axle {i}", (x, -23, WR), (x, 23, WR), D, 80, "body")
        for g, L in ((1, "R"), (-1, "L")):
            n = f"{i} {'right' if g > 0 else 'left'}"; s.round_wheel(f"W{i}{L}", f"Wheel {n}", (x, g*22.2, WR), g, 6.1, WR, DARK, "body", [fl("side", disc(x, WR, 7.5), PALE), fl("side", disc(x, WR, 2.6, 20), RED)]+[fl("side", disc(x+5*math.cos(t), WR+5*math.sin(t), .8, 10), DARK) for t in np.arange(8)*math.pi/4], n=18, short=n)
    for g, L in ((1, "R"), (-1, "L")):
        w = "right" if g > 0 else "left"; y = sorted((g*20.2, g*31))
        B("G"+L, f"Side locker, {w}", (boxsec(-73, 30, *y, 9), boxsec(-73, 30, *y, 26.5)), RED, "body", [fl("side", R(x, 11.5, x+22, 24), STEEL) for x in (-46, -21, 4)]+[ln("side", (x, z), (x+22, z)) for x in (-46, -21, 4) for z in (14.6, 17.7, 20.8)]+[fl("side", R(-70, 12, -50, 15), DARK), fl("side", R(-70, 18.5, -50, 21.5), DARK)])
        B("H"+L, f"Rear locker, {w}", (boxsec(88, 115, *y, 9), boxsec(88, 115, *y, 26.5)), RED, "body", [fl("side", R(92, 12, 111, 24), STEEL), fl("back", R(min(g*23, g*29), 13, max(g*23, g*29), 23), YEL)])
    B("N", "Bumper", side([(-102.8, 26.5), (-119, 26.5), (-121, 22), (-121, 11), (-117, 8), (-102.8, 8)], -31, 31), WHITE, "body", mir("front", R(17, 13.5, 28, 20), YEL)+[fl("front", R(-13, 12, 13, 21), DARK)])
    # cab and body
    win = [("side", dict(pts=[(-115.5, 47), (-109.5, 68), (-97, 68), (-97, 47)], fill=GLASS)), ("side", dict(pts=R(-92, 47, -72, 68), fill=GLASS)), ("side", dict(pts=R(-94.5, 28.5, -69, 70.5), w=.4)), ("side", dict(pts=[(-117.5, 28.5), (-117.5, 46), (-110.8, 70.5), (-94.5, 70.5), (-94.5, 28.5)], w=.4)), fl("side", R(-91, 41.5, -85, 43.3), DARK), fl("side", R(-102, 41.5, -96, 43.3), DARK)]
    B("C", "Cab", side([(-120, 26.7), (-120, 46), (-112, 73), (-64, 73), (-64, 26.7)], -31, 31), RED, "body", win+[fl(v, R(-130, 33, 130, 37), YEL) for v in ("side", "front")]+[fl("front", R(-28, 48, 28, 70), GLASS), ln("front", (0, 48), (0, 70), w=.6)]+[ln("front", (-14, z), (14, z), w=.5) for z in (29, 31, 39.5, 42)], h=5.5)
    shut = [(-57, 27), (-28, 27), (1, 27), (30, 27), (59, 27), (88, 22)]
    B("B", "Body", tubex(-62, 115, 31, 26.7, 52), RED, "body", [fl(v, R(-130, 28.5, 130, 32), YEL) for v in ("side", "back")]+[("side", dict(pts=R(x, 34, x+w-2, 50), fill=STEEL)) for x, w in shut]+[ln("side", (x, z), (x+w-2, z)) for x, w in shut for z in (37.2, 40.4, 43.6, 46.8)]+[fl("back", R(-14, 34, 14, 50), STEEL)]+mir("back", R(20, 36, 27, 47), DEEP)+[fl("top", R(-55, y, 40, y+7), STEEL) for y in (-27, 20)], h=5.5)
    for g, L in ((1, "R"), (-1, "L")): B("L"+L, f"Blue light, {'right' if g > 0 else 'left'}", (boxsec(-108, -96, *sorted((g*14.5, g*29)), 73.2), boxsec(-107, -97, *sorted((g*15.5, g*28)), 79)), BLUE, "body", h=3.8)
    # turntable: pedestal with fixed tube, turning drum and fork
    B("P", "Pedestal", (octa(52.2, 24), octa(57.5, 21)), DARK, "body", [], [((TX, 0, 52.2), H), ((TX, 0, 57.5), H)], h=3.8)
    B("Q", "Turning drum", (octa(58, 23), octa(63.5, 23)), PALE, "table", [ln("side", (0, 60.7), (130, 60.7), w=.4)], [((TX, 0, 58), H), ((TX, 0, 63.5), H)], h=3.8)
    s.bracket("K", "Ladder fork", TX, 0, 63.7, PZ, 46, 24, 11, H, STEEL, "table"); s.hole(s.pieces["K"], "K", (TX, 0, 63.7), H)
    for a in LIFT:
        x, z = pin(a)
        for y in (-12, 12): s.hole(s.pieces["K"], "K", (x, y, z), PIN)
    s.tube("X4", "Mast", (TX, 0, 52), (TX, 0, 64.6), D, 80, "body"); s.cap("C1", "Mast cap", (TX, 0, 65), (0, 0, 1), 9.3, DARK, "body")
    s.tube("X5", "Ladder axle", (TX, -13.6, PZ), (TX, 13.6, PZ), D, 80, "table")
    for g, L in ((1, "R"), (-1, "L")): s.cap("C2"+L, "Axle cap", (TX, g*14, PZ), (0, g, 0), 9.5, DARK, "table")
    # ladder: rails and rungs are printed; the inner section slides in the outer one
    def rungs(x0, x1, w, zm, h):
        n = int((x1-x0)//9); X = [x0+5+9*i for i in range(n)]
        return [fl(v, R(x-1, -w+3, x+1, w-3), DARK) for v in ("top", "bot") for x in X]+[ln(v, (x0, q), (x1, q), w=.35) for v in ("top", "bot") for q in (-w+3, w-3)]+[ln("side", (X[i], zm+(h if i % 2 else -h)), (X[i+1], zm-(h if i % 2 else -h)), w=.5) for i in range(n-1)]+[ln("side", (x0, zm+q), (x1, zm+q), w=.35) for q in (-h, h)]
    B("M", "Ladder, outer part", tubex(-95, 88, 11, PZ-8, PZ+8), PALE, "ladder", rungs(-95, 56, 11, PZ, 5.2), caps="")
    s.grip("M", (TX, -11, PZ), (TX, 11, PZ))
    B("I", "Ladder, inner part", tubex(-109, 64, 9.5, PZ-7.7, PZ+5.9), YEL, "inner", rungs(-109, 64, 9.5, PZ-.75, 4.4), caps="A")
    for y in (-11, 11): s.hole(s.pieces["M"], "M", (-85, y, PZ-1), PIN)
    for e in SLIDE:
        for y in (-9.5, 9.5): s.hole(s.pieces["I"], "I", (-85+e, y, PZ-1), PIN)
    def pad(key, name, x, w, z, group, up):              # stop: seven layers of 0.2 mm; two stops (2.8) must be thicker than the gap between the ladders (about 2.3)
        pc = Piece("", "x"); f = pc.add([V(x, -w, z), V(x+6, -w, z), V(x+6, w, z), V(x, w, z)]); k = 1
        for i in range(6):
            a, b = f.p3[k], f.p3[(k+1) % 4]; X = x if abs(a[0]-x) > 3 else x+6; e = V(0, 0, up*.02*(i+1))
            f = pc.hinge(f, [a, b, V(X, b[1], b[2]), V(X, a[1], a[2])], -f.n, a, b); far = [j for j in range(4) if abs(f.p3[j][0]-X) < .01 and abs(f.p3[(j+1) % 4][0]-X) < .01]; k = far[0]
        s.reg(key, name, pc, DARK, group)
    pad("S1", "Stop, outer", -94.5, 10, PZ+7.6, "ladder", -1); pad("S2", "Stop, inner", 28, 8.5, PZ+6.1, "inner", 1)
    B("T", "Rescue cage", (boxsec(-127, -109.2, -13, 13, PZ-9.5), boxsec(-129, -109.2, -14.5, 14.5, PZ+7)), RED, "inner", [fl(v, R(-200, PZ+4.5, 200, PZ+8), WHITE) for v in ("front", "side", "back")]+[ln(v, (q, PZ-9), (q, PZ+4.5), w=.4) for v in ("front",) for q in (-7, 0, 7)], caps="A", h=4)
    s.place(("GR", "F"), ("GL", "F"), ("HR", "F"), ("HL", "F"), ("N", "F"), ("C", "F"), ("B", "F"), ("LR", "C"), ("LL", "C"), ("P", "B"), ("K", "Q"), ("T", "I"), ("S2", "I")); return s
ORDER = "F I C C2L GR W1Lt B X5 LR M X4 S2 X3 X2 X1 T S1 W3L W3R GL K W2Lf W3Rf HL W1Lf LL Q P C2R N W2R W1L W3Lt W2Lt C1 W1Rf W2L HR W1R W1Rt W3Rt W2Rt W2Rf W3Lf".split()
POSE = dict(turn=-28, lift=40, slide=80)

def words(s):
    I = s.items; ev = list(s.pieces); wh = [k for k in ev if k[0] == "W"]; ax = ["X1", "X2", "X3"]; low = ["F", "GR", "GL", "HR", "HL", "N"]; hull = low+["C", "B", "LR", "LL"]; tab = ["P", "Q", "K", "X4", "C1"]; lad = ["M", "I", "S1", "S2", "T"]; g = lambda k: 1 if k[-1] == "R" else -1
    s.cover = [(I(ev, pose=POSE), (35, 14), (106, 70, 182, 124)), (I(ev), (145, 18), (160, 12, 122, 58))]
    s.intro = lambda n, p, colour: [("Size", ["24 cm long and 6 cm wide. Fully up, the ladder reaches 36 cm high.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["The ladder turns all the way round, lifts to 60 degrees and slides out 11 cm. The wheels roll."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages.", "2 toothpicks, as pins for the ladder.", "Modelling clay: a lump in the chassis, so that it doesn't tip over.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all holes while the part is still flat. Prick the small pin holes with a toothpick.", "A thin outline with a letter shows where that part is glued on."])]
    s.names = [("F G H N", "chassis, side and rear lockers, bumper"), ("W X", "wheels (t: tyre, f: outer face), tubes"), ("C B L", "cab, body, blue lights"), ("P Q K", "pedestal, drum, ladder fork"), ("M I", "outer and inner part of the ladder"), ("S T", "stops, rescue cage"), ("C1 C2", "caps")]
    s.steps = [
    ("Tubes", ax+["X4", "X5"], I(["X10", "X40", "X50"], move={"X10": (130, 0, 20), "X50": (0, 0, 8)}), (35, 18), "Snip between the small flaps. Roll each strip round a pencil, the way the arrows point, with the printed side out. Glue the last turn and take out the pencil. Keep the flaps straight until the tube is in its place."),
    ("Chassis and lockers", low, I(low, move={"GR": (0, 14, 0), "HR": (0, 14, 0), "GL": (0, -14, 0), "HL": (0, -14, 0), "N": (-14, 0, 0)}), (35, 20), "Glue the chassis F, with a lump of clay in the back half before you close it. Glue the lockers G and H on its sides and the bumper N at the front, all with their tops level: the cab and the body will stand on them."),
    ("Wheels", wh, I(wh+ax, low, {k: (0, dict(t=16, f=30).get(k[-1], 8)*g(k[:3]), 0) for k in wh}), (35, 14), "Roll the tyre strips t to rings and fold their flaps in. Glue the disc with the hole on one side of each ring. Push the axles X1, X2 and X3 through the chassis, without glue. Put a cup on each end, fold the flaps of the axle open inside it, like a flower, and glue them. Glue the outer faces f on last."),
    ("Cab and body", ["C", "B", "LR", "LL"], I(["C", "B", "LR", "LL"], low+wh+ax, {"C": (0, 0, 16), "B": (0, 0, 16), "LR": (0, 0, 28), "LL": (0, 0, 28)}), (35, 16), "Glue the cab C and the body B as closed boxes. Glue them on the chassis and the lockers: the cab stands over the front wheels, and a small gap stays between cab and body. Glue the blue lights L on the cab."),
    ("Pedestal", ["P", "X4"], I(["P", "X41"]), (35, -28), "Look from below: push the mast X4 up through the pedestal P. Fold the bottom flaps open and glue them flat under the pedestal. When it is dry, glue the pedestal on the body, on the outline. That locks the mast."),
    ("Drum and fork", ["Q", "K", "C1"], I(["Q", "K", "C1", "P", "X4"], ["B"], {"Q": (0, 0, 14), "K": (0, 0, 24), "C1": (0, 0, 32)}), (35, 24), "Fold the ears of the fork K double and glue the layers, hole on hole. Glue K on the drum Q. Slide them on the mast, without glue. Fold the top flaps open inside the fork and glue cap C1 on them. The drum must turn freely."),
    ("Ladder", ["M", "I", "S1", "S2"], I(["M", "I", "S2"], move={"I": (175, 0, 0), "S2": (175, 0, 14)}), (145, 22), "Glue the two parts of the ladder as long tubes. Fold the stops S over and over to thick strips. Glue S1 inside the front end of M, against the top. Glue S2 on top of I, 9 cm from its closed end... see the next step."),
    ("Slide and cage", ["T"], I(["M", "I", "T"], pose=dict(slide=80), move={"T": (-14, 0, 0)}), (35, 18), ""),
    ("Lift", ["X5", "C2R", "C2L"], I(["M", "I", "T", "X5", "C2R", "C2L"], ["Q", "K", "P", "B"], {"C2R": (0, 16, 0), "C2L": (0, -16, 0)}, dict(lift=20)), (35, 16), "Put the ladder in the fork and push axle X5 through all the holes. The snips in the ladder grip the axle. Fold the flaps open and glue on the caps C2. No glue on the ladder or the fork."),
    ("Pins", [], I(ev, pose=dict(turn=-60, lift=60, slide=115)), (35, 12), "Cut two pieces of toothpick, 3 cm long. One goes through the fork, under the ladder: its four holes hold the ladder at 0, 20, 40 or 60 degrees. The other goes through both parts of the ladder, near the front of M: it holds the ladder in, or out by 4, 8 or 11 cm."),
    ("Ready for action", [], I(ev, pose=dict(turn=-90, lift=20, slide=40)), (35, 20), "Before you turn the ladder, lift it above the blue lights. With the ladder far out to the side, check that the truck stands firmly; add clay under the body if it doesn't. To drive, slide the ladder in and lay it flat over the cab."),
    ]
    s.steps[6] = s.steps[6][:4]+("Glue the two parts of the ladder as long tubes; the front of I is closed. Prick the pin holes. Fold the stops S over and over into thick strips, 6 mm wide. Glue S1 inside the front end of M, against the top. Glue S2 across the top of I, on the outline.",)
    s.steps[7] = s.steps[7][:4]+("Push I into M from behind, with its closed end first. It must slide easily. Pull it out until the two stops touch: they keep it from falling out. Then glue the rescue cage T on the closed end of I. The top of the cage stays open.",)

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
