# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Nauta, an original deep-sea diving robot of 160 g paper with moving joints. Run: uv run make_deep_sea_robot.py
All joints are tubes rolled round a pencil, locked by flaps that fold open. Mm in the standing pose, see shared/robot.py."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *

COPPER, SAND, GREEN, DARK, GLASS, GLOW, STEEL = "#C9743F", "#EBD9B4", "#4E7F6B", "#2B3436", "#1F4E5A", "#FFD978", "#8A9499"
D, H = 8.4, 9.                                            # thickness of the tubes, plain holes
SX, SZ, EZ, KZ, HZ, NX = 6, 190, 150, 92, 138, -5         # shoulder, elbow, knee and hip axles, spine
LEG, ARM = 17, 41.3                                       # distance from the middle to legs and arms
def octo(x0, x1, w, c, z, y=0): return [(a, y+b, z) for a, b in ((x0+c, -w), (x1-c, -w), (x1, -w+c), (x1, w-c), (x1-c, w), (x0+c, w), (x0, w-c), (x0, -w+c))]
def limb(x, z0, z1, y, w=7.5): return side([(x-4.5, z0), (x+4.5, z0), (x+8.5, z0+4.5), (x+8.5, z1-4.5), (x+4.5, z1), (x-4.5, z1), (x-8.5, z1-4.5), (x-8.5, z0+4.5)], y-w, y+w)
bolts = lambda v, pts, c=DARK: [fl(v, disc(a, b, .9, 12), c) for a, b in pts]

def build():
    s = Robot(file="deep-sea-robot", title="Nauta", sub="Deep-sea robot with moving joints, for adults", accent="#A3562A", packing=(1.8, 2.), order=ORDER)
    s.joints = dict(waist=("z", NX, 0), neck=("z", NX, 0)); s.chains = dict(hips=[], torso=["waist"], head=["neck"])
    for L in "RL":
        s.joints |= {"sh"+L: ("y", SX, SZ), "el"+L: ("y", SX, EZ), "hip"+L: ("y", 0, HZ), "kn"+L: ("y", 0, KZ)}
        s.chains |= {"arm"+L: ["sh"+L, "waist"], "fore"+L: ["el"+L, "sh"+L, "waist"], "thigh"+L: ["hip"+L], "shin"+L: ["kn"+L, "hip"+L]}
    B = s.block
    for g, L in ((1, "R"), (-1, "L")):
        w = "right" if g > 0 else "left"; c, a = g*LEG, g*ARM; sh, th, ar, fo = "shin"+L, "thigh"+L, "arm"+L, "fore"+L
        B("F"+L, f"Boot, {w}", side([(-32, 0), (20, 0), (20, 14), (14, 22), (-13, 22), (-32, 11)], c-12.5, c+12.5), DARK, sh, [fl("side", R(-40, 4, 30, 7), COPPER), fl("front", R(c-20, 4, c+20, 7), COPPER), fl("back", R(c-20, 4, c+20, 7), COPPER)])
        B("S"+L, f"Shin, {w}", (boxsec(-12, 12, c-11, c+11, 22.2), boxsec(-10, 10, c-10, c+10, 80)), GREEN, sh, [fl(v, R(-60, 22, 60, 30), COPPER) for v in ("front", "back", "side")]+[ln(v, (-60, z), (60, z), w=.3) for v in ("back", "side") for z in (46, 63)])
        zx = lambda z: -12+2*(z-22.2)/57.8-.15
        B("G"+L, f"Knee guard, {w}", side([(zx(60), 60), (zx(79), 79), (-11.8, 101), (-15, 98), (-17, 82), (-16, 64)], c-7, c+7), COPPER, sh, bolts("front", [(c+i, z) for i in (-4.5, 4.5) for z in (68, 95)]))
        s.bracket("K"+L, f"Knee fork, {w}", 0, c, 80.2, KZ, 17, 16, 8.5, H, STEEL, sh)
        B("T"+L, f"Thigh, {w}", limb(0, 83.6, 146.4, c), SAND, th, [ln(v, (-60, z), (60, z), w=.3) for v in ("front", "back", "side") for z in (106, 122)])
        s.grip("T"+L, *[(0, c+e, z) for e in (-7.5, 7.5) for z in (KZ, HZ)])
        s.tube("X1"+L, f"Knee tube, {w}", (0, c-9.6, KZ), (0, c+9.6, KZ), D, 90, sh)
        for i, e in ((1, -1), (2, 1)): s.cap(f"C{i}{L}", "Knee cap", (0, c+e*9.9, KZ), (0, e, 0), 9.5, COPPER, sh)
        s.cap("C5"+L, "Hip cap", (0, g*26.5, HZ), (0, g, 0), 9.5, COPPER, "hips")
        B("U"+L, f"Upper arm, {w}", limb(SX, EZ-8.4, SZ+8.4, a), SAND, ar, [ln(v, (-60, z), (60, z), w=.3) for v in ("front", "back", "side") for z in (166, 174)])
        s.grip("U"+L, *[(SX, a+e, z) for e in (-7.5, 7.5) for z in (EZ, SZ)])
        s.bracket("E"+L, f"Elbow fork, {w}", SX, a, EZ-11.8, EZ, 17, 16, 8.5, H, STEEL, fo)
        s.tube("X2"+L, f"Elbow tube, {w}", (SX, a-9.6, EZ), (SX, a+9.6, EZ), D, 90, fo)
        for i, e in ((3, -1), (4, 1)): s.cap(f"C{i}{L}", "Elbow cap", (SX, a+e*9.9, EZ), (0, e, 0), 9.5, COPPER, fo)
        B("L"+L, f"Forearm, {w}", (boxsec(SX-10.5, SX+10.5, a-10, a+10, 104), boxsec(SX-9, SX+9, a-9, a+9, 138)), GREEN, fo, [fl(v, R(-60, 104, 60, 111), COPPER) for v in ("front", "back", "side")]+[ln(v, (-60, 125), (60, 125), w=.3) for v in ("front", "back", "side")])
        B("H"+L, f"Hand, {w}", (boxsec(SX-7.5, SX+7.5, a-6.5, a+6.5, 92), boxsec(SX-7.5, SX+7.5, a-6.5, a+6.5, 103.8)), STEEL, fo)
        for i, e in ((1, -1), (2, 1)):
            lo, hi = sorted((SX+e*3.6, SX+e*7.3)); lo2, hi2 = sorted((SX+e*3.2, SX+e*5.2)); B(f"J{i}{L}", f"Claw, {w}", (boxsec(lo2, hi2, a-4, a+4, 79), boxsec(lo, hi, a-6, a+6, 91.8)), STEEL, fo, h=3.4)
        s.cap("C6"+L, "Shoulder cap", (SX, g*50.6, SZ), (0, g, 0), 12, COPPER, "torso", 0, [("side", dict(pts=disc(SX, SZ, 8.5), w=.3))]+[("side", dict(pts=disc(SX+10*math.cos(t), SZ+10*math.sin(t), .8, 12), fill=DARK)) for t in np.arange(6)*math.pi/3])
        B("A"+L, f"Air tank, {w}", (octo(18.2, 32.2, 7, 4, 166, g*11), octo(18.2, 32.2, 7, 4, 202, g*11)), COPPER, "torso", [ln("back", (-60, z), (60, z), w=.4) for z in (173, 195)], h=3.6)
    # hips and body
    B("W", "Hip block", (boxsec(-12, 12, -8.8, 8.8, 127), boxsec(-12, 12, -8.8, 8.8, 149.8)), GREEN, "hips", [], [((0, y, HZ), H) for y in (-8.8, 8.8)])
    B("B", "Belt", (boxsec(-15, 15, -24, 24, 150), boxsec(-15, 15, -24, 24, 158)), COPPER, "hips", bolts("front", [(y, 154) for y in (-20, -10, 0, 10, 20)]), [((NX, 0, 150), H), ((NX, 0, 158), H)])
    B("D", "Waist", (octo(-15, 14, 21, 4.5, 158.4), octo(-20, 18, 33, 6, 170)), DARK, "torso", [], [((NX, 0, 158.4), H), ((NX, 0, 170), H)])
    B("V", "Barrel", (octo(-20, 18, 33, 6, 170.2), octo(-20, 18, 33, 6, 204)), GREEN, "torso",
        [fl(v, R(-60, z, 60, z+3), COPPER) for v in ("front", "back", "side") for z in (170, 201)]+[fl("front", disc(0, 186, 9, 40), SAND), ("front", dict(pts=disc(0, 186, 7.2, 40), w=.2)), ln("front", (0, 186), (4.5, 190), w=.6, c="#C0392B")]+bolts("front", [(8.1*math.cos(t), 186+8.1*math.sin(t)) for t in np.arange(8)*math.pi/4]),
        [((NX, 0, 170.2), H), ((NX, 0, 204), H), ((SX, 33, SZ), H), ((SX, -33, SZ), H)])
    B("Q", "Collar", (octo(-19, 14, 17, 7, 204.2), octo(-19, 14, 17, 7, 210)), COPPER, "torso", [], [((NX, 0, 204.2), H), ((NX, 0, 210), H)])
    s.tube("X3", "Hip axle", (0, -26.2, HZ), (0, 26.2, HZ), D, 90, "hips"); s.tube("X4", "Shoulder axle", (SX, -50.3, SZ), (SX, 50.3, SZ), D, 90, "torso")
    s.tube("X5", "Spine", (NX, 0, 149.9), (NX, 0, 212.2), D, 90, "hips"); s.cap("C7", "Spine cap", (NX, 0, 212.6), (0, 0, 1), 9.5, COPPER, "hips")
    # head
    B("M", "Helmet", (octo(-22, 16, 20, 8, 210.6), octo(-22, 16, 20, 8, 238)), COPPER, "head", [("side", dict(pts=disc(-3, 224, 8, 40), fill=DARK)), ("side", dict(pts=disc(-3, 224, 6, 40), fill=GLASS)), ln("back", (-60, 214), (60, 214), w=.3), ln("back", (-60, 234), (60, 234), w=.3)], [((NX, 0, 210.6), H)])
    q = s.show["M0"] = Piece("", "x"); q.faces = [f for f in s.pieces["M"].faces if f.n[2] < .9]; s.group["M0"] = "head"
    B("O", "Dome", (octo(-22, 16, 20, 8, 238.2), octo(-17, 11, 15, 6, 250)), COPPER, "head")
    R8 = lambda x, r: [(x, r*math.cos(t), 224+r*math.sin(t)) for t in (np.arange(8)+.5)*math.pi/4]
    B("P", "Window", (R8(-27.5, 11), R8(-22.2, 11)), DARK, "head", [fl("front", disc(0, 224, 8.4, 40), GLASS), fl("front", disc(0, 224, 4.6, 40), GLOW), fl("front", disc(0, 224, 2, 24), DARK), fl("front", disc(-4.6, 228.6, 1.3, 16), "#FFFFFF")], h=3.6)
    # lantern in the right hand
    a = ARM; B("Y1", "Lantern, grip", (boxsec(SX-2.5, SX+2.5, a-2.5, a+2.5, 70.2), boxsec(SX-2.5, SX+2.5, a-2.5, a+2.5, 100)), DARK, "foreR", h=3.2)
    B("Y2", "Lantern, roof", (boxsec(SX-9, SX+9, a-9, a+9, 63.2), boxsec(SX-3.5, SX+3.5, a-3.5, a+3.5, 70)), COPPER, "foreR", h=3.6)
    B("Y3", "Lantern", (boxsec(SX-7.5, SX+7.5, a-7.5, a+7.5, 44), boxsec(SX-7.5, SX+7.5, a-7.5, a+7.5, 63)), DARK, "foreR", [fl(v, R(o-5, 47, o+5, 60), GLOW) for v, os in (("front", (a,)), ("back", (a,)), ("side", (SX,))) for o in os], h=3.6)
    f = next(f for f in s.pieces["HR"].faces if f.n[2] < -.9); s.pieces["HR"].cuts.append([f.flat(V(SX+i, a+j, 92)) for i, j in R(-2.8, -2.8, 2.8, 2.8)])
    s.place(*[(k+L, p+L) for L in "RL" for k, p in (("S", "F"), ("G", "S"), ("K", "S"), ("E", "L"), ("H", "L"), ("J1", "H"), ("J2", "H"))], ("AR", "V"), ("AL", "V"), ("W", "B"), ("V", "D"), ("Q", "V"), ("P", "M"), ("O", "M"), ("Y2", "Y3"), ("Y1", "Y2"))
    return s

ORDER = "V M D SR SL FR C5R X4 X3 X5 UL FL O UR TL TR LR Q AR LL GL B AL X2L W GR C1R X2R EL Y3 ER HR X1R KL X1L P KR Y2 J2R C7 C6L J1R HL Y1 C3R C6R J2L C5L C4L C4R C2L C1L J1L C2R C3L".split()
LEGS = lambda L: [k+L for k in ("F", "S", "G", "K", "T", "X1", "C1", "C2")]
ARMS = lambda L: [k+L for k in ("U", "E", "X2", "C3", "C4", "L", "H", "J1", "J2")]
LAMP = ["Y1", "Y2", "Y3"]; TORSO = ["D", "V", "Q", "AR", "AL"]
POSE = dict(shR=60, elR=40, shL=-20, elL=70, hipR=22, knR=-22, hipL=-14, knL=-10, waist=14, neck=-16)

def words(s):
    I = s.items; ev = list(s.pieces); up = lambda ks, d: {k: d for k in ks}; allp = lambda *c: [k for k in ev if k in c or k[:-1] in c]
    s.cover = [(I(ev, pose=POSE), (35, 12), (108, 22, 100, 170)), (I(ev), (145, 14), (212, 28, 76, 140))]
    s.intro = lambda n, p, colour: [("Size", ["25 cm tall and 10 cm wide.", f"{n} parts on {p} pages. Print every page once."]),
        ("What moves", ["Head, waist, shoulders, elbows, hips and knees. The lantern can be taken out of the hand."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages.", "Modelling clay: a small lump in each boot.", "Tools: scissors, craft knife, steel ruler, white glue, and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all round holes while the part is still flat.", "A thin outline with a letter shows where that part is glued on.", "L and R are the robot's own left and right."])]
    s.names = [("F S G T", "boot, shin, knee guard, thigh"), ("K E", "forks for the knees and elbows"), ("X1-X5", "tubes to roll: knee, elbow, hip, shoulder, spine"), ("C1-C7", "round caps"), ("U L H J", "upper arm, forearm, hand, claws"), ("W B D V Q", "hip block, belt, waist, barrel, collar"), ("A", "air tanks"), ("M O P", "helmet, dome, window"), ("Y", "lantern")]
    both = LEGS("R")+LEGS("L"); low = ["W", "B", "X3", "C5R", "C5L"]+both; arms = ARMS("R")+ARMS("L")
    s.steps = [
    ("Roll the tubes", allp("X1", "X2", "X3", "X4", "X5"), I(["X40", "X30", "X1R0"], move={"X30": (0, 0, 30), "X1R0": (0, -17, 46)}), (35, 18),
     "Snip between the small flaps. Roll each strip round a pencil, the way the arrows point, with the printed side out. The flaps come last, on the outside. Glue the last turn and take out the pencil. Keep the flaps straight until the tube is in its place."),
    ("Holes that grip", allp("K", "E", "T", "U"), I(["TR", "KR"], move={"KR": (0, 0, -12)}), (35, 18),
     "The thighs T and upper arms U have small holes with six snips: cut out the circle, cut the snips, and leave the little tongues. They press on the tube, so that the robot holds its pose. The other holes are plain. Fold each ear of the forks K and E double and glue the layers together, hole on hole."),
    ("Legs", allp("F", "S", "G"), I(["FR", "SR", "GR", "KR"], move={"FR": (0, 0, -14), "GR": (-14, 0, 0), "KR": (0, 0, 10)}), (35, 14),
     "Glue the boxes. Press a lump of clay in the heel of each boot F before you close it: the robot stands more firmly. Glue the shin S on the boot, the knee guard G on the front of the shin and the fork K on top, always in the outline."),
    ("Knees", allp("C1", "C2"), I(["TR", "X1R", "C1R", "C2R"], ["FR", "SR", "GR", "KR"], {"C1R": (0, -14, 0), "C2R": (0, 14, 0)}), (35, 14),
     "Put the thigh T between the ears of the fork and push tube X1 through all the holes. Fold its flaps open like a flower. Put glue on the outside of the flaps only and press on the caps C1 and C2. No glue on the thigh or the fork."),
    ("Spine and belt", ["B", "X5", "W"], I(["B", "X51", "W"], move={"W": (0, 0, -16)}), (35, -24),
     "Look from below: push spine X5 through both holes of the belt B. Fold the bottom flaps open and glue them flat under the belt. Then glue the hip block W over them, on the outline. That locks the spine. The flaps at the top stay straight."),
    ("Hips", ["X3", "C5R", "C5L"], I(["X3", "C5R", "C5L"]+both, ["W", "B", "X51"], up(LEGS("R"), (0, 6, 0)) | up(LEGS("L"), (0, -6, 0)) | {"C5R": (0, 22, 0), "C5L": (0, -22, 0)}), (35, 12),
     "Push axle X3 through the hip block and slide a leg on each side, with the boots pointing forward. Fold the flaps open and glue on the caps C5. No glue on the legs or the hip block."),
    ("Barrel", TORSO, I(TORSO, move={"D": (0, 0, -14), "Q": (0, 0, 12), "AR": (18, 0, 0), "AL": (18, 0, 0)}), (145, 20),
     "Glue waist D under the barrel V and collar Q on top, with the holes on top of each other. A pencil through the holes keeps them in line while the glue dries. Glue the two air tanks A on the back."),
    ("Arms", allp("L", "H", "J1", "J2", "C3", "C4"), I(ARMS("R"), move={"HR": (0, 0, -8), "J1R": (0, 0, -16), "J2R": (0, 0, -16), "C3R": (0, -10, 0), "C4R": (0, 10, 0)}), (35, 14),
     "Glue the hand H under the forearm L, two claws J under the hand and the fork E on top. The right hand has a square hole for the lantern. Join the elbow like the knee, with the upper arm U, tube X2 and the caps C3 and C4."),
    ("Shoulders", ["X4", "C6R", "C6L"], I(["X4", "C6R", "C6L"]+arms, TORSO, up(ARMS("R"), (0, 5, 0)) | up(ARMS("L"), (0, -5, 0)) | {"C6R": (0, 22, 0), "C6L": (0, -22, 0)}), (35, 14),
     "Push axle X4 through the barrel, in front of the air tanks. It passes behind the hole for the spine. Slide an arm on each side, fold the flaps open and glue on the big caps C6."),
    ("Body and helmet", ["M", "C7"], I(["M0", "C7", "X5"], TORSO+arms+low+["X4", "C6R", "C6L"], {"C7": (0, 0, 44)}), (35, 46),
     "Slide the barrel over the spine, without glue. Glue the helmet M, but leave its top open, and slide it on too. Reach in from above, fold the last flaps open and glue cap C7 on top of them. Now the body and the head turn, but can't fall off."),
    ("Dome, window and lantern", ["O", "P"]+LAMP, I(["M", "O", "P"]+LAMP, [k for k in ev if k not in ["M", "O", "P"]+LAMP], {"O": (0, 0, 12), "P": (-12, 0, 0), "Y1": (0, 0, -22), "Y2": (0, 0, -28), "Y3": (0, 0, -36)}), (35, 14),
     "Glue the top of the helmet shut, then the dome O on top and the window P at the front. Glue the lantern Y together and push its grip into the right hand, without glue. A joint that gets loose: put a strip of waste paper round the tube."),
    ]

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
