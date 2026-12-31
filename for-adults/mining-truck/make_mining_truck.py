# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely", "numpy", "pillow"]
# ///
"""Giant mining truck, about 1:75, with a dump body that tips and six turning wheels, of 160 g paper. Run: uv run make_mining_truck.py
Mm, x from the front to the back, y to the driver's right, z from the ground."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from robot import *

YEL, YEL2, DARK, GLASS, STEEL, PALE, WHITE, RED2, GREY1 = "#EDB12C", "#D99A1E", "#2B2F33", "#9FC0CE", "#8C949A", "#D5DADD", "#FFFFFF", "#C8322B", "#59626A"
D, H, PIN = 8.4, 9., 2.2                                  # pencil tubes, holes, toothpick holes
AX, WR, WW = (42, 138), 27, 19.5                          # axles; radius and width of the wheels
PX, PZ = 160, 47                                          # pivot of the dump body
TIP = (20, 45)                                            # positions of the dump body, in degrees
FLOOR = lambda x: 60+12*(x-78)/114                        # underside of the dump body
def tubex(x0, x1, w, z0, z1): return tuple([(x, -w, z0), (x, w, z0), (x, w, z1), (x, -w, z1)] for x in (x0, x1))
def pin(a, d=14., h=9.0): t = math.radians(a); return PX-d*math.cos(t)-h*math.sin(t), PZ+d*math.sin(t)-h*math.cos(t)
def ring(x, z, r, n=48): return [(x+r*math.cos(t), z+r*math.sin(t)) for t in (np.arange(n)+.5)*2*math.pi/n]

def build():
    s = Robot(file="mining-truck", title="Giant Mining Truck", sub="1:75 dump truck with a body that tips, for adults", inspired="Inspired by the Caterpillar 797F. Not made or approved by Caterpillar.", accent="#8A6206", packing=(1.6, 2.), turns=dict(angles=range(0, 360, 90)), order=ORDER)
    s.joints = dict(tip=("y", PX, PZ)); s.chains = dict(body=[], tip=["tip"]); B = s.block
    # frame, axles and wheels
    B("F", "Frame", tubex(10, 182, 16, 14, 38), DARK, "body", [fl("back", R(-13, 18, 13, 24), RED2)], [((x, y, WR), H) for x in AX for y in (-16, 16)], h=5)
    def rim(x, r=15):
        a = [fl("side", ring(x, WR, r), YEL), fl("side", ring(x, WR, r-3.6), YEL2), fl("side", disc(x, WR, 6), YEL), fl("side", disc(x, WR, 3, 20), DARK)]
        return a+[fl("side", disc(x+(r-1.8)*math.cos(t), WR+(r-1.8)*math.sin(t), .7, 10), DARK) for t in np.arange(12)*math.pi/6]
    s.tube("X1", "Axle, front", (AX[0], -34.3, WR), (AX[0], 34.3, WR), D, 70, "body"); s.tube("X2", "Axle, back", (AX[1], -41.8, WR), (AX[1], 41.8, WR), D, 70, "body")
    for g, L in ((1, "R"), (-1, "L")):
        w = "right" if g > 0 else "left"
        s.round_wheel("W1"+L, f"Wheel, front {w}", (AX[0], g*33.5, WR), g, WW, WR, DARK, "body", rim(AX[0]), n=28, short="front "+w, h=3.6)
        s.round_wheel("W2"+L, f"Wheel, back {w}", (AX[1], g*41, WR), g, WW, WR, DARK, "body", rim(AX[1]), n=28, short="back "+w, r0=25, h=3.6)
        s.round_wheel("W3"+L, f"Inner wheel, {w}", (AX[1], g*21.5, WR), g, 19.1, 25, DARK, "body", (), n=28, short="inner "+w, r0=WR, h=3.6, through=True)
        y = sorted((g*16.2, g*32.5)); B("H"+L, f"Front axle box, {w}", (boxsec(31, 53, *y, 16), boxsec(31, 53, *y, 37.8)), DARK, "body", [], [((AX[0], g*q, WR), H) for q in (16.2, 32.5)], h=4.5)
        y = sorted((g*16.2, g*37)); B("T"+L, f"Tank, {w}", side([(75, 26), (80, 21), (101, 21), (106, 26), (106, 40), (101, 45), (80, 45), (75, 40)], *y), YEL2, "body", [fl("side", R(82, 28, 99, 38), YEL)], h=4.5)
        y = sorted((g*26.2, g*58)); B("B"+L, f"Bumper, {w}", (boxsec(-2, 9.8, *y, 14), boxsec(-2, 9.8, *y, 26)), YEL, "body", [fl("front", R(min(g*46, g*55), 17, max(g*46, g*55), 23), PALE)], h=4.5)
        P = [(g*54, 26.2), (g*42, 26.2), (g*28, 59.8), (g*40, 59.8)]; P = P if g > 0 else P[::-1]
        B("S"+L, f"Stairs, {w}", frontal(P, -1, 9), PALE, "body", [ln("front", (g*(52.5-14*k/8), 28+4.1*k), (g*(42.3-14*k/8), 28+4.1*k), w=1.1, c=DARK) for k in range(8)], h=4)
    # front: radiator, engine, deck, cab and cabinet
    B("G", "Radiator", (boxsec(-2, 9.8, -26, 26, 14), boxsec(-2, 9.8, -26, 26, 59.8)), YEL, "body", [fl("front", R(-20, 29, 20, 56), DARK)]+[ln("front", (-20, z), (20, z), w=.4, c=GREY1) for z in range(32, 55, 3)]+[ln("front", (0, 29), (0, 56), w=.9, c=GREY1), fl("front", R(-14, 17, 14, 24), DARK)], h=5)
    B("E", "Engine", tubex(10, 66, 24, 38.2, 59.8), DARK, "body", [fl("side", R(16, 42, 58, 56), GREY1)]+[ln("side", (x, 42), (x, 56), w=.5, c=DARK) for x in range(22, 58, 6)], h=5)
    B("D", "Deck", side([(-2, 60), (-2, 63.4), (68, 63.4), (68, 60)], -62, 62), YEL, "body", [ln("top", (x, -60), (x, 60), w=.2, c=YEL2) for x in range(4, 68, 5)], h=5)
    win = [fl(v, p, GLASS) for v, p in (("front", R(-53, 74, -27, 86)), ("back", R(-53, 74, -27, 86)), ("side", R(11, 73, 23, 86)), ("side", R(26, 73, 38, 86)))]
    B("C", "Cab", side([(8, 63.6), (8, 72), (10, 89), (41, 89), (41, 63.6)], -56, -24), YEL, "body", win+[ln("side", (24.5, 63.6), (24.5, 87.5), w=.3)], h=5)
    B("K", "Cabinet", (boxsec(12, 44, 22, 54, 63.6), boxsec(12, 44, 22, 54, 80)), PALE, "body", [fl("side", R(15, 66, 27, 77), STEEL), fl("side", R(29, 66, 41, 77), STEEL), fl("front", R(25, 66, 51, 77), STEEL)]+[ln("front", (25, z), (51, z), w=.4) for z in (69, 72, 75)], h=5)
    # railing of two layers with a foot that is glued on the deck
    def rail(key, name, P, hint, k, art): s.plate(key, name, P, hint, k, YEL, "body", flap=(k+2) % 4, art=art)
    bars = lambda v, a, b: [fl(v, R(q+1.2, z0, q+10.6, z1), WHITE) for q in np.arange(a, b-9, 10.6+1.2/9) for z0, z1 in ((66, 69), (70.2, 73))]
    rail("RF", "Railing, front", [(-1, -60, 63.5), (-1, 60, 63.5), (-1, 60, 74), (-1, -60, 74)], (-1, 0, 0), 2, bars("front", -60, 60))
    rail("RR", "Railing, right", [(0, 61, 63.5), (62, 61, 63.5), (62, 61, 74), (0, 61, 74)], (0, 1, 0), 2, bars("side", 0, 62))
    rail("RL", "Railing, left", [(0, -61, 63.5), (62, -61, 63.5), (62, -61, 74), (0, -61, 74)], (0, -1, 0), 2, bars("side", 0, 62))
    # tipping: fork on the frame, keel beam under the dump body
    s.bracket("J", "Fork", PX, 0, 38.2, PZ, 43, 22.4, 10, H, STEEL, "body")
    for a in TIP:
        for y in (-11.2, 11.2): x, z = pin(a); s.hole(s.pieces["J"], "J", (x, y, z), PIN)
    kz = lambda x: FLOOR(x)-.2
    B("M", "Keel beam", side([(102, 39.4), (163, 39.4), (168.4, 46), (168.4, kz(168.4)), (102, kz(102))], -9.8, 9.8), YEL2, "tip", [], [((PX, y, PZ), H) for y in (-9.8, 9.8)], h=5)
    s.tube("X3", "Axle of the dump body", (PX, -12.6, PZ), (PX, 12.6, PZ), D, 70, "body", h=4.4)
    for g, L in ((1, "R"), (-1, "L")): s.cap("C"+L, "Axle cap", (PX, g*13, PZ), (0, g, 0), 8.7, DARK, "body")
    # dump body: floor with double sides, and the front wall with the canopy
    a, b = (78, 192), (56, 64); ztop = lambda x: 97.; pc = Piece("", "x"); f = pc.add([V(a[0], -b[0], FLOOR(a[0])), V(a[0], b[0], FLOOR(a[0])), V(a[1], b[0], FLOOR(a[1])), V(a[1], -b[0], FLOOR(a[1]))])
    xf = lambda z: 78-12*(z-60)/37                       # the front wall leans forward
    for g in (1, -1):
        k = (b[1]-b[0])/37; yy = lambda x, z: g*(b[0]+k*(z-FLOOR(x))*37/(97-60))
        n0 = [V(78, g*b[0], 60), V(192, g*b[0], 72)]; m = np.cross(n0[1]-n0[0], V(xf(97), g*b[1], 97)-n0[0]); Y = lambda x, z: g*b[0]+(-(m[0]*(x-78)+m[2]*(z-60))/m[1])
        top0, top1 = V(66, Y(66, 97), 97), V(188, Y(188, 92), 92); w = pc.hinge(f, [n0[0], n0[1], top1, top0], (0, g, -.2), n0[0], n0[1])
        e = V(0, -g*.8, 0); inn = [top0, top1, n0[1]+e+V(-.3, 0, .8), n0[0]+e+V(.3, 0, .8)]; pc.hinge(w, inn, (0, -g, .2), top0, top1)
        YT = abs(Y(66, 97))
    for i in (0, 1): f2 = pc.faces[1+2*i]
    posts = [q for x in range(92, 186, 18) for q in [fl("side", [(x, FLOOR(x)), (x+5, FLOOR(x+5)), (x+4.4, 100), (x-.6, 100)], YEL2)]]
    s.reg("P", "Dump body", pc, YEL, "tip", posts+[ln("bot", (x, -56), (x, 56), w=.5, c=YEL2) for x in range(96, 190, 18)])
    pc = Piece("", "x"); p = [V(78.4, -b[0]+1, 60.8), V(78.4, b[0]-1, 60.8), V(66.4, YT-1, 96.8), V(66.4, -YT+1, 96.8)]; w = pc.add([p[0], p[1], p[2], p[3]] if normal([p[0], p[1], p[2], p[3]])[0] < 0 else [p[1], p[0], p[3], p[2]])
    c0, c1 = V(2, 58, 99.3), V(2, -58, 99.3); u = pc.hinge(w, [p[2], p[3], c1, c0], (0, 0, -1), p[2], p[3]); up = V(0, 0, .5); t = pc.hinge(u, [c0, c1, p[3]+up, p[2]+up], (0, 0, 1), c0, c1)
    pc.edge_tab(t, p[3]+up, p[2]+up, h=7)
    pc.edge_tab(w, p[0], p[1], h=6)
    for i, j in ((0, 3), (1, 2)): pc.edge_tab(w, p[i], p[j], h=6)
    s.reg("N", "Front wall and canopy", pc, YEL, "tip", [fl("front", R(-12, 68, 12, 90), YEL2)]+[ln("top", (x, -70), (x, 70), w=.6, c=YEL2) for x in range(8, 66, 14)])
    y0 = b[0]-1.6; q = [V(79.2, -y0, 61), V(191.6, -y0, 72.8), V(191.6, y0, 72.8), V(79.2, y0, 61)]; k = (YT-b[0])/37; pc = Piece("", "x"); f = pc.add(q)      # lining: a second layer for the floor and the front wall
    pc.hinge(f, [q[0], q[3], V(67.6, y0+k*35, 96.6), V(67.6, -y0-k*35, 96.6)], (1, 0, .3), q[0], q[3])
    s.reg("Q", "Lining of the dump body", pc, STEEL, "tip", [ln("top", (x, -80), (x, 80), w=.4, c=GREY1) for x in range(92, 190, 14)])
    s.place(("HR", "F"), ("HL", "F"), ("TR", "F"), ("TL", "F"), ("G", "F"), ("BR", "G"), ("BL", "G"), ("E", "F"), ("D", "E"), ("D", "G"), ("SR", "D"), ("SL", "D"), ("C", "D"), ("K", "D"), ("J", "F"), ("M", "P")); return s
ORDER = "W2Lf W3Rf K W1Rt W2Rf P N HR SL J D X1 F HL RR RL G W3L E CR W3Rt W1Lf M W1L TR C Q SR BR RF W2L W1R BL CL TL X2 X3 W1Rf W3R W1Lt W2Lt W3Lt W3Lf W2R W2Rt".split()

def words(s):
    I = s.items; ev = list(s.pieces); wh = [k for k in ev if k[0] == "W"]; g = lambda k: 1 if "R" in k else -1; sides = lambda K, d: {k: (0, d*g(k), 0) for k in K}
    low = ["F", "HR", "HL", "TR", "TL"]; front = ["G", "E", "BR", "BL", "D", "SR", "SL"]; top = ["C", "K", "RF", "RR", "RL"]; tub = ["P", "M", "N", "Q"]; ax = ["X1", "X2"]
    s.cover = [(I(ev, pose=dict(tip=45)), (35, 14), (112, 80, 172, 116)), (I(ev), (35, 16), (176, 8, 108, 70))]
    s.intro = lambda n, p, colour: [("Size", ["20 cm long, 13 cm wide and 10 cm tall. With the dump body up: 20 cm.", f"{n} parts on {p} pages. Print every page once."]), ("What moves", ["The dump body tips up and stays up at 20 or 45 degrees. All six wheels turn."]),
        ("You need", ["Paper: A4 printing paper, 160 g, for all pages.", "1 toothpick, as the pin that holds the dump body up.", "Tools: scissors, craft knife, steel ruler, white glue and a round pencil to roll the tubes on."]),
        ("Before you start", ["Print at 'Actual size' / 100%, not 'Fit to page', and check the 5 cm line on each page."]+([] if colour else ["Colour with pencils, not paint or wet markers: water warps the paper."])+["Score every fold before you cut. Cut all round holes while the part is still flat. Prick the small pin holes with a toothpick.", "A thin outline with a letter shows where that part is glued on.", "L and R are the driver's left and right."])]
    s.names = [("F H T", "frame, front axle boxes, tanks"), ("W X", "wheels (t: tyre, f: outer face), tubes"), ("G E B", "radiator, engine, bumpers"), ("D S R", "deck, stairs, railings"), ("C K", "cab, cabinet"), ("CR CL", "round axle caps"), ("P N Q M", "dump body, front wall, lining, keel beam"), ("J", "fork")]
    s.steps = [
    ("Frame, axle boxes and tanks", low+ax, I(low+["X10", "X20"], move={**sides(low[1:], 18), "X10": (0, 90, 0), "X20": (0, 90, 0)}), (35, 18), "Glue the frame F, the axle boxes H and the tanks T as closed boxes. Glue H and T on the frame, on the outlines, hole on hole. Snip between the small flaps of the axles X1 and X2. Roll them round a pencil, the way the arrows point, printed side out, and glue the last turn."),
    ("Wheels", wh, I(wh+ax, low, {k: (0, (dict(W1=8, W3=4, W2=44)[k[:2]]+dict(t=8, f=22 if k[1] != "3" else 14).get(k[-1], 0))*(1 if k[2] == "R" else -1), 0) for k in wh}), (35, 14), "Roll the tyre strips t to rings and fold their flaps in. Glue the disc with the hole on one side: a cup. Close W3 with its face f, on its narrow side. Push the axles through the frame, without glue. Slide W3 on the back axle. Put on the cups W1 and W2, narrow side of W2 inwards. Fold the flaps of the axle open inside them and glue. Glue the faces f on, and W3 to W2."),
    ("Front and deck", front, I(front, low+wh+ax, {"G": (-14, 0, 0), "BR": (-14, 12, 0), "BL": (-14, -12, 0), "SR": (-26, 12, 0), "SL": (-26, -12, 0), "E": (0, 0, 8), "D": (0, 0, 30)}), (35, 20), "Glue all the parts as closed boxes. Glue the engine E on the frame and the radiator G on its front. Glue the bumpers B beside the radiator. Glue the deck D on the engine and the radiator. The stairs S go between the bumpers and the deck."),
    ("Cab and railings", top, I(top, front+low+wh, {"C": (0, 0, 16), "K": (0, 0, 16), "RF": (-14, 0, 4), "RR": (0, 14, 4), "RL": (0, -14, 4)}), (35, 24), "Glue the cab C and the cabinet K on the deck. The cab stands on the driver's left. Fold the railings double and glue them. Fold their flaps inwards and glue them along the edges of the deck."),
    ("Dump body", tub, I(tub, move={"N": (-26, 0, 8), "Q": (0, 0, 44), "M": (0, 0, -26)}), (35, 26), "Fold the sides of P double and glue them: that makes them stiff. Fold the canopy of N double too. Glue the flaps of N inside the dump body. Then glue the lining Q over the floor, the front wall and the flaps. Glue the keel beam M under the floor, on the outline."),
    ("Fork and axle", ["J", "X3", "CR", "CL"], I(["J", "X3", "CR", "CL"], ["F", "M"], {"CR": (0, 14, 0), "CL": (0, -14, 0)}, dict(tip=20)), (35, 20), "Fold the ears of the fork J double, hole on hole, and glue them. Glue J on the back of the frame. Put the keel beam in the fork and push the tube X3 through all the holes. Fold its flaps open and glue the caps C on them. No glue on the beam: it must turn."),
    ("Tip it up", [], I(ev, pose=dict(tip=45)), (145, 16), "Lift the dump body and push a 3 cm piece of toothpick through the fork, under the keel beam. The lower holes hold the body at 20 degrees, the upper holes at 45. Take the toothpick out to lower it. Let it down gently: the beam rests on the frame. Time to load!"),
    ]

if __name__ == "__main__": s = build(); words(s); s.main(HERE)
