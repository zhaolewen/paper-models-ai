# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Display model of an attack helicopter, inspired by the Boeing AH-64 Apache, 1:48, of 160 g paper only; both rotors turn. Run: uv run make_attack_helicopter.py
Simplified shapes from public main dimensions. Mm, x from the nose to the tail, z from the ground."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *

OLIVE, SHADE, GLASS, DARK, STEEL, PALE = "#6B7050", "#565B42", "#A9C3CC", "#2C2F30", "#7D8488", "#C9C9B4"
MX, TX, TZ, D, H = 112, 298, 78, 8.4, 9.                 # mast, tail rotor axle, mast tube and hole
def sec(x, w, z0, z1, c): return [(x, y, z) for y, z in ((-w+c, z0), (w-c, z0), (w, z0+c), (w, z1-c), (w-c, z1), (-w+c, z1), (-w, z1-c), (-w, z0+c))]
def box4(x, y0, y1, z0, z1): return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
def octa(x, y, z0, r): return [(x+r*math.cos(t), y+r*math.sin(t), z0) for t in (np.arange(8)+.5)*math.pi/4]
def octx(x, y, z, r): return [(x, y+r*math.cos(t), z+r*math.sin(t)) for t in (np.arange(8)+.5)*math.pi/4]
hw = lambda x: 9+5*(x-14)/86; roof = lambda x: 44+6*(x-14)/86

def build():
    s = Robot(file="attack-helicopter", title="Attack Helicopter", inspired="Inspired by the Boeing AH-64 Apache. Not made or approved by Boeing.", sub="1:48 paper helicopter with turning rotors, for adults", accent="#565B42", packing=(1.8, 2.), order=ORDER)
    s.joints = dict(rot=("z", MX, 0), tail=("y", TX, TZ)); s.chains = dict(body=[], rot=["rot"], tail=["tail"]); B = s.block; line = lambda v, *p: ln(v, *p, w=.25)
    # body
    B("A", "Front body", (sec(14, 9, 26, 44, 3), sec(100, 14, 20, 50, 3)), OLIVE, "body", [line("side", (x, 0), (x, 60)) for x in (30, 58, 84)]+[("side", dict(pts=R(62, 40, 80, 46)))])
    B("B", "Middle body", (sec(100.2, 14, 20, 50, 3), sec(170, 11, 28, 50, 3)), OLIVE, "body", [line("side", (x, 0), (x, 60)) for x in (134, 152)]+[("side", dict(pts=R(137, 32, 149, 44)))])
    B("C", "Tail boom", (sec(170.2, 11, 28, 50, 3), sec(282, 4.5, 39, 50, 3)), OLIVE, "body", [line("side", (x, 0), (x, 60)) for x in (198, 226, 254)], h=4)
    B("N", "Nose sensor", (box4(3, -7, 7, 25, 36), box4(13.8, -8, 8, 27, 39)), DARK, "body", [fl("front", R(-6, 27, -1, 34), GLASS), fl("front", disc(3.3, 30.5, 2.3, 20), GLASS)], h=4)
    B("P", "Night sensor", (box4(6, -3.5, 3.5, 39.2, 43.8), box4(13.8, -3.5, 3.5, 39.2, 43.8)), DARK, "body", [fl("front", disc(0, 41.5, 1.6, 20), GLASS)], h=3.2)
    B("D", "Cockpit", side([(27, roof(27)+.15), (45, 60), (60, 61.5), (68, 67), (92, 69), (98, 69), (98, roof(98)+.15)], -10, 10), OLIVE, "body",
        [("side", dict(pts=p, fill=GLASS)) for p in ([(33, 47.5), (46, 58), (46, 48)], [(48, 48), (48, 58.3), (60, 59.5), (62, 60), (62, 49)], [(64.5, 49), (64.5, 61.5), (70, 65), (78, 65.6), (78, 50)], [(80, 50.5), (80, 66), (92, 66.8), (95, 62), (95, 51)])]+[fl("front", R(-8, 47.5, 8, 58), GLASS), fl("front", R(-8, 62.5, 8, 66), GLASS), ln("front", (0, 46), (0, 59), w=.4)]+[fl("top", R(48, -8, 59, 8), GLASS), fl("top", R(72, -8, 90, 8), GLASS)])
    B("E", "Rotor housing", side([(98.2, 50.2), (98.2, 68), (126, 68), (169, 55), (169, 50.2)], -8, 8), OLIVE, "body", [line("side", (128, 50), (128, 70)), line("top", (128, -9), (128, 9))]+[ln("back", (-6, z), (6, z), w=.3) for z in (52, 53.2)], [((MX, 0, 50.2), H), ((MX, 0, 68), H)])
    for g, L in ((1, "R"), (-1, "L")):
        w = "right" if g > 0 else "left"; o = lambda *y: sorted(g*t for t in y)
        n = lambda x, a, b, z0, z1, c: [(x, g*y, z) for y, z in ((a, z0), (b-c, z0), (b, z0+c), (b, z1-c), (b-c, z1), (a, z1))]
        B("F"+L, f"Engine, {w}", (n(103, 8.2, 20.5, 50.4, 64, 3.5), n(158, 8.2, 20.5, 50.4, 64, 3.5)), SHADE, "body", [fl("front", disc(g*14, 57.2, 4.2, 24), DARK)]+[line("side", (x, 0), (x, 80)) for x in (118, 140)])
        B("J"+L, f"Exhaust, {w}", (box4(158.2, *o(9.5, 19), 52, 62.5), box4(172, *o(12.5, 22), 52, 64)), DARK, "body", [ln("side", (150, z), (180, z), w=.3) for z in (55.5, 59)], h=4)
        q = lambda x, d, z0, z1: [(x, g*y, z) for y, z in ((hw(x)+.15, z0), (hw(x)+d, z0), (hw(x)+d, z1), (hw(x)+.15, z1))]
        B("G"+L, f"Side bay, {w}", (q(38, 4.5, 26, 34), q(100, 6.5, 23.2, 37)), OLIVE, "body", [line("side", (x, 0), (x, 60)) for x in (54, 78)]+[("side", dict(pts=R(82, 26, 96, 34)))], h=4)
        B("S"+L, f"Wheel leg, {w}", ([(x, y, 26-2.8*(x-38)/62-.15) for x, y in ((74, o(13.2, 18.6)[0]), (82, o(13.2, 18.6)[0]), (82, o(13.2, 18.6)[1]), (74, o(13.2, 18.6)[1]))], boxsec(66, 72, *o(13.2, 18.6), 4)), SHADE, "body", h=3.4)
        B("W"+L, f"Wheel, {w}", side([(69+7.2*math.cos(t), 7.2+7.2*math.sin(t)) for t in (np.arange(10)+.5)*math.pi/5], *o(18.8, 23.6)), DARK, "body", [("side", dict(pts=disc(69, 7.2, 3.2, 24), fill=PALE))], h=3)
        for i, y, pod in ((1, 30, 0), (2, 46, 1)):
            B(f"Y{i}{L}", f"Pylon {i}, {w}", (boxsec(107, 123, *o(y-1.7, y+1.7), 28.2), boxsec(107, 123, *o(y-1.7, y+1.7), 32.9)), SHADE, "body", h=3.2)
            if pod: B(f"T{i}{L}", f"Rocket pod, {w}", (octx(94, g*y, 22, 6.6), octx(134, g*y, 22, 6.6)), SHADE, "body", [fl("front", disc(g*y+a, 22+b, 1, 12), DARK) for a, b in ((0, 0), (0, 3), (0, -3), (2.6, 1.5), (-2.6, 1.5), (2.6, -1.5), (-2.6, -1.5))]+[line("side", (x, 0), (x, 40)) for x in (100, 128)], h=3.2)
            else: B(f"T{i}{L}", f"Missile rack, {w}", (box4(98, *o(y-5.5, y+5.5), 17, 28), box4(132, *o(y-5.5, y+5.5), 17, 28)), DARK, "body", [fl("front", disc(g*y+a, 22.5+b, 2, 16), PALE) for a in (-2.7, 2.7) for b in (-2.7, 2.7)]+[ln("side", (90, 22.5), (140, 22.5), w=.5, c=PALE)], h=3.6)
    B("H", "Wing, one piece", (boxsec(104, 126, -54.5, 54.5, 33.1), boxsec(104, 126, -54.5, 54.5, 36.9)), OLIVE, "body", [line("top", (120, -54.5), (120, 54.5))]+[line("top", (100, y), (130, y)) for y in (-38, 38)], h=4)
    def slot(key, x0, x1, z0, z1):
        for f in s.pieces[key].faces:
            if abs(f.n[1]) > .97:
                y = lambda x, z: f.p3[0][1]-((x-f.p3[0][0])*f.n[0]+(z-f.p3[0][2])*f.n[2])/f.n[1]; s.pieces[key].cuts.append([f.flat(V(x, y(x, z), z)) for x, z in R(x0, z0, x1, z1)])
    slot("B", 103.7, 126.3, 32.8, 37.2)
    gz = lambda x: 26-6*(x-14)/86-.15
    B("K", "Gun mount", side([(42, gz(42)), (58, gz(58)), (56, 14), (44, 14)], -4.5, 4.5), DARK, "body", [], [((44-(17.5-14)/(gz(42)-14)*2, 0, 17.5), 3.2)], h=3.4)
    s.peg("X3", "Gun barrel", (24, 0, 17.5), (52, 0, 17.5), 3., 45, "body", DARK)
    # tail
    B("U", "Tail fin", side([(262, 50.2), (282.2, 50.2), (282.2, 39.2), (297, 39.2), (312, 88), (296, 88)], -3, 3), OLIVE, "body", [line("side", (285, 40), (302, 88))], [((TX, y, TZ), 5.3) for y in (-3, 3)], h=4); slot("U", 283.8, 294.7, 42.7, 46.2)
    B("V", "Tailplane, one piece", (boxsec(284, 294.5, -35, 35, 43), boxsec(284, 294.5, -35, 35, 46)), OLIVE, "body", [line("top", (291, -35), (291, 35))], h=3.6)
    B("Z", "Tail wheel leg", side([(262, 36.9), (278, 38.5), (287, 12), (291, 9), (291, 3), (287, 0), (281, 0), (277, 3), (277, 9), (281, 13)], -2.6, 2.6), SHADE, "body", [("side", dict(pts=disc(284, 5.6, 5.6, 28), fill=DARK)), ("side", dict(pts=disc(284, 5.6, 2.2, 20), fill=PALE))], h=3)
    # rotors
    B("Q", "Mast collar", (octa(MX, 0, 68.2, 10.5), octa(MX, 0, 73, 9)), SHADE, "body", [], [((MX, 0, 68.2), H), ((MX, 0, 73), H)], h=3.4)
    B("R", "Rotor hub", (octa(MX, 0, 73.5, 17), octa(MX, 0, 78.3, 17)), DARK, "rot", [], [((MX, 0, 73.5), H), ((MX, 0, 78.3), H)], h=3.8)
    for i, (cx, cy) in enumerate(((-1, 0), (0, 1), (1, 0), (0, -1)), 1):
        P = lambda r, t, z: (MX+cx*r-cy*t, cy*r+cx*t, z); B(f"L{i}", f"Rotor blade {i}", tuple([P(r, -5.5, 78.5), P(r, 5.5, 78.5), P(r, -5.5, 80.3)] for r in (6, 152)), SHADE, "rot", [fl("top", [P(r, t, 0)[:2] for r, t in ((144, -8), (155, -8), (155, 8), (144, 8))], PALE)], caps="")
    s.cap("M", "Hub cover", (MX, 0, 80.7), (0, 0, 1), 16, DARK, "rot", H); s.cap("C1", "Mast cap", (MX, 0, 82.9), (0, 0, 1), 9.5, SHADE, "body")
    B("O", "Radar dome", (octa(MX, 0, 83.1, 12), octa(MX, 0, 93, 10)), OLIVE, "body", [line("side", (90, 86), (130, 86))], h=4)
    bar = lambda f: [f(-29, -4.2), f(29, -4.2), f(29, 4.2), f(-29, 4.2)]; a = math.radians(55)
    s.plate("I1", "Tail rotor blades 1", bar(lambda u, v: (TX+u, -4., TZ+v)), (0, -1, 0), 0, DARK, "tail", None, [], [((TX, -4., TZ), 5.3)])
    s.plate("I2", "Tail rotor blades 2", bar(lambda u, v: (TX+u*math.cos(a)-v*math.sin(a), -5., TZ+u*math.sin(a)+v*math.cos(a))), (0, -1, 0), 0, DARK, "tail", None, [], [((TX, -5., TZ), 5.3)])
    s.cap("C4", "Tail rotor hub 1", (TX, -4.4, TZ), (0, -1, 0), 6, SHADE, "tail", 5.3); s.cap("C5", "Tail rotor hub 2", (TX, -5.4, TZ), (0, -1, 0), 6, SHADE, "tail", 5.3)
    s.cap("C2", "Tail cap, left", (TX, -7.7, TZ), (0, -1, 0), 6.5, SHADE, "body"); s.cap("C3", "Tail cap, right", (TX, 3.6, TZ), (0, 1, 0), 6.5, SHADE, "body")
    s.tube("X1", "Mast", (MX, 0, 50), (MX, 0, 82.5), D, 90, "body"); s.tube("X2", "Tail rotor axle", (TX, 3.3, TZ), (TX, -7.4, TZ), 5., 80, "body", h=3.6)
    s.place(("B", "A"), ("C", "B"), ("N", "A"), ("P", "A"), ("D", "A"), ("E", "B"), ("K", "A"), ("U", "C"), ("Z", "C"), ("Q", "E"), ("O", "C1"), *[(f"L{i}", "R") for i in (1, 2, 3, 4)], *[(a+L, b) for L in "RL" for a, b in (("F", "E"), ("J", "F"+L), ("G", "A"), ("S", "G"+L), ("W", "S"+L), ("Y1", "H"), ("Y2", "H"), ("T1", "Y1"+L), ("T2", "Y2"+L))])
    return s
ORDER = "B C C1 A N D Z E L4 L1 X1 FR U L2 L3 FL T1L T2R T2L R GR T1R O JL Y1R P C4 I1 I2 H SR X2 V Y1L Q JR C3 X3 K GL SL WL Y2L M C2 WR Y2R C5".split()

def words(s):
    I = s.items; ev = list(s.pieces); both = lambda *c: [k+L for k in c for L in "RL"]; up = lambda ks, d: {k: d for k in ks}
    hull = ["A", "B", "C"]; blades = ["L1", "L2", "L3", "L4"]; arms = both("Y1", "Y2", "T1", "T2"); top = ["E"]+both("F", "J")
    s.cover = [(I(ev, pose=dict(rot=33, tail=20)), (35, 20), (104, 74, 186, 118)), (I(ev, pose=dict(rot=33)), (145, 16), (160, 12, 122, 66))]
    s.intro = lambda n, p, colour: [("Size", ["31 cm long, with a rotor of 30 cm.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["The main rotor and the tail rotor turn."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages.", "Tools: scissors, craft knife, steel ruler, white glue, tweezers, a round pencil and a toothpick to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all holes and slots while the part is still flat.", "A thin outline with a letter shows where that part is glued on.", "L and R are the pilot's left and right."])]
    s.names = [("A B C", "front body, middle body, tail boom"), ("D N P K", "cockpit, sensors, gun mount"), ("E Q R M O", "rotor housing, collar, hub, cover, dome"), ("F J G", "engines, exhausts, side bays"), ("H Y T", "wing, pylons, pods and racks"), ("L I", "main and tail rotor blades"), ("S W Z", "wheel legs, wheels, tail wheel"), ("U V", "fin, tailplane"), ("X C", "tubes and caps")]
    s.steps = [
    ("Tubes", ["X1", "X2", "X3"], I(["X10", "X20", "X3"], move={"X10": (-60, 0, 0), "X20": (-215, 0, -10), "X3": (45, 0, 24)}), (35, 18), "Snip between the small flaps. Roll the mast X1 round a pencil, and X2 and the gun barrel X3 round a toothpick: X2 becomes 5 mm thick, X3 3 mm. Follow the arrows, printed side out. Glue the last turn. Keep the flaps straight for now."),
    ("Body", hull, I(hull, move={"A": (-16, 0, 0), "C": (16, 0, 0)}), (35, 18), "Cut the two slots in B first. Glue the front body A, the middle body B and the tail boom C as closed boxes. Then glue them end to end on a flat table, with the tops in one line. The top of the body is straight from B to the tail."),
    ("Wing", ["H"], I(["H"], hull, {"H": (0, 34, 0)}), (35, 20), "The wing H is one long box. Push it through both slots until it sticks out equally far on each side. Look from above: it must be square to the body. Then put glue round the slots."),
    ("Nose, cockpit and gun", ["N", "P", "D", "K", "X3"], I(["N", "P", "D", "K", "X3"], ["A", "B", "H"], {"N": (-12, 0, 0), "P": (-12, 0, 6), "D": (0, 0, 14), "K": (0, 0, -8), "X3": (-10, 0, -8)}), (35, 14), "Glue the cockpit D on the front body, with its back against the joint of A and B. Glue the sensors N and P on the nose. Push the barrel X3 into the gun mount K, and glue K under the nose."),
    ("Mast and rotor housing", ["E", "X1"], I(["E", "X11"]), (35, -28), "Look from below: push the mast X1 up through both holes of the housing E. Fold the bottom flaps open like a flower and glue them flat under the housing. When it is dry, glue E on the body behind the cockpit. That locks the mast."),
    ("Engines and side bays", both("F", "J", "G"), I(top+["X11"]+both("G"), hull+["D", "H"], up(["FR", "JR"], (0, 14, 0)) | up(["FL", "JL"], (0, -14, 0)) | {"GR": (0, 12, 0), "GL": (0, -12, 0), "JR": (12, 14, 0), "JL": (12, -14, 0)}), (35, 22), "Glue the exhausts J behind the engines F; they point a little outwards. Glue the engines against the housing E. Glue the long side bays G on the front body, on the outlines."),
    ("Wheels", both("S", "W")+["Z"], I(both("S", "W")+["Z"], hull+["H", "GR", "GL"], up(both("S", "W"), (0, 0, -10)) | {"WR": (0, 9, -10), "WL": (0, -9, -10), "Z": (0, 0, -10)}), (35, 8), "Glue the legs S under the side bays and the wheels W on the outside of the legs. Glue the tail wheel leg Z under the tail boom. Put the model on the table and check that it stands level before the glue is hard."),
    ("Fin and tailplane", ["U", "V"], I(["U", "V"], ["C", "Z"], {"U": (10, 0, 8), "V": (10, 32, 8)}), (145, 18), "Cut the slots and holes in the fin U. Glue it on the tail boom: it sits on top and also against the end. Push the tailplane V through the slot, equally far on each side, and glue it."),
    ("Tail rotor", ["X2", "I1", "I2", "C4", "C5", "C2", "C3"], I(["X2", "I1", "I2", "C4", "C5", "C2", "C3"], ["U"], {"I1": (0, -7, 0), "C4": (0, -11, 0), "I2": (0, -16, 0), "C5": (0, -20, 0), "C2": (0, -28, 0), "C3": (0, 10, 0)}), (-35, 14), "Push axle X2 through the fin. Fold its flaps on the right side open, glue them on the fin and add cap C3. Glue blades I1, ring C4, blades I2 and ring C5 on each other. Slide them on without glue, fold the flaps open and add cap C2."),
    ("Main rotor", ["Q", "R", "M"]+blades, I(["Q", "R", "M"]+blades, [], {"Q": (0, 0, -16), "M": (0, 0, 14)}), (35, 28), "Fold each blade L into a flat tube and glue its flap. Glue the four blades on the hub R, on the outlines, exactly square to each other. Glue the cover M on top, hole above hole. Glue the collar Q on the housing, round the mast."),
    ("Put the rotor on", ["C1", "O"], I(["R", "M", "C1", "O", "X1"]+blades, [k for k in ev if k not in ["R", "M", "C1", "O", "X1"]+blades], up(["R", "M"]+blades, (0, 0, 8)) | {"C1": (0, 0, 20), "O": (0, 0, 30)}), (35, 18), "Glue the pylons Y under the wing, with the racks T1 and the pods T2 below them. Slide the rotor on the mast, without glue. Fold the top flaps open, glue on cap C1, and glue the dome O on the cap. Leave a small gap, so that the rotor turns."),
    ]
    s.steps[-1][1].extend(arms)
if __name__ == "__main__": s = build(); words(s); s.main(HERE)
