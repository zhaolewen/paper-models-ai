# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab", "pymupdf", "shapely"]
# ///
"""Beep the Robot Mask for children, on one A4 page. Run: uv run make_robot_mask.py   Sizes in mm."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "shared"))
from mask import *

STEEL, LIGHT, DARK, TEAL, YEL, RED, ORG, GRN = "#8FB8D6", "#CFE3F0", "#3E5C80", "#36B5B0", "#FFD15C", "#EE5D5D", "#FF9A4D", "#8ED16F"
W, SIDE, T0, T1 = 56, 86, 18, -8                     # half the front, the edge of the side, the flap for the strap
def rr(x0, y0, x1, y1, r): return list(box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r).exterior.coords)[:-1]
FRONT = unary_union([Polygon([(-W, -78), (-44, -90), (44, -90), (W, -78), (W, 60), (44, 72), (-44, 72), (-W, 60)]), box(-4, 70, 4, 86), Point(0, 90).buffer(9)])
FRONT = list(FRONT.exterior.coords)[:-1]
RIGHT = [(W, -62), (74, -54), (SIDE, -36), (SIDE, 36), (74, 48), (W, 54)]
HOLES = [oval(s * EYE, 0, 19, 16) for s in (-1, 1)]; MOUTH = rr(-27, -75, 27, -63, 5)
NOSE = [(-9, -14), (-16, -45), (16, -45), (9, -14)]     # cut on three sides; it stays on at the top

def screw(x, y, r=2.6): return [P(circle(x, y, r), LIGHT), line([(x - r * .6, y - r * .6), (x + r * .6, y + r * .6)], .4)]
def front_art():
    a = [P(FRONT, STEEL)] + [P(circle(0, 90, 9), RED), P(circle(-3, 93, 2.2), WHITE), P(rect(-4, 72, 8, 9.4)[0], DARK), P(rect(-13, 66, 26, 6)[0], DARK)]
    a += [P(rr(-38, 27, 38, 60, 5), DARK), P(rr(-34, 31, 2, 56, 3), "#BDF0E4")]        # screen, buttons
    a.append(line([(-34, 43), (-26, 43), (-23, 50), (-18, 36), (-14, 47), (-11, 43), (2, 43)], .9))
    for i, c in enumerate((RED, YEL, GRN, TEAL, ORG, WHITE)): a.append(P(circle(12 + 9.5 * (i % 3), 50 - 13 * (i // 3), 3.6), c))
    a += [P(rr(-54, -21, 54, 21, 12), LIGHT)]
    for s, c in ((-1, TEAL), (1, YEL)):
        a.append(P(oval(s * EYE, 0, 23.5, 20), c))
        for k in range(12):
            t = math.pi * (k + .5) / 6; a.append(P(circle(s * EYE + 21.2 * math.cos(t), 18 * math.sin(t), 1), WHITE, w=.25))
    a.append(P(NOSE, ORG)); a += [line([(-h, y), (h, y)], .6) for y, h in ((-23, 7), (-29, 8.5), (-35, 10))]
    a += [P(rr(-40, -83, 40, -55, 6), DARK), P(rr(-36, -79, 36, -59, 4), WHITE)]
    a += [line([(x, -79), (x, -59)], .5) for x in range(-27, 28, 9)]
    for s in (-1, 1): a += [P(circle(s * 37, -37, 9), RED), P(circle(s * 37, -37, 5.5), "#FFB3A8")] + screw(s * 48, 60) + screw(s * 48, -78) + screw(s * 47, 35)
    return a
def side_art(s):
    m = (lambda q: q) if s > 0 else mirror
    a = [P(m(RIGHT), TEAL), P(m(rr(61, 30, 74, 41, 2)), YEL), P(circle(s * 71, 5, 13), DARK), P(circle(s * 71, 5, 9), YEL), P(star(s * 71, 5, 6.5)[0], RED)]
    return a + [P(m(rr(61, y, 80, y + 4, 1.8)), LIGHT) for y in (-19, -27, -35)] + screw(s * 64, -47)

def build():
    g = MaskPage("Mask and straps"); p = Part(g, "Mask"); f = place(106, 99.5); p.face(FRONT, front_art(), f)
    for s in (-1, 1):
        p.face(RIGHT if s > 0 else mirror(RIGHT), side_art(s), f); p.folds.append((f(s * W, -62), f(s * W, 54)))
    flaps(g, p, f, SIDE, T1, T0, "#A9DEDB")
    for h in HOLES + [MOUTH]: hole(g, p, f, h)
    cutline(p, f, NOSE, False)
    for i, (n, k) in enumerate((("Strap A", dict(glue=True, top=[130])), ("Strap B", dict(glue=True, top=[130])), ("Strap C", dict(top=[58 + 10 * q for q in range(9)])))):
        x = 206.5 + BAND + i * 28; fs = place(x, 24, math.pi / 2)
        if n != "Strap C": strap(g, n, fs, 148, 90, ((75, 11), n.upper()), colour="#DDEBF7", **k)
        else:
            q = strap(g, n, fs, 148, 90, ((97, 2.2), "STRAP C: cut the slit that fits"), colour="#DDEBF7", **k); q.cuts.append((fs(10, 0), fs(10, BAND / 2 + 1)))
    return [g]
def draw_model(pen, X, Y, _):
    fold = lambda s: lambda x, y: (s * (W + (abs(x) - W) * .62), y - (abs(x) - W) * .12)
    worn(pen, X + 7, 134, .56, [(RIGHT if s > 0 else mirror(RIGHT), [], side_art(s), fold(s), .85) for s in (-1, 1)] + [(FRONT, HOLES + [MOUTH], front_art(), lambda x, y: (x, y), 1)])
    hook_picture(pen, X + 7, 18)
if __name__ == "__main__":
    setup(HERE, "robot-mask", "Beep the Robot Mask", "An easy mask for children to print, cut and wear", "#2C7FA8", "17 cm wide, 19 cm tall. For heads of 48 to 56 cm.", [
        ("Colour", "the black and white page before you cut anything."),
        ("Cut out", "the mask and the three straps. Leave the two flaps on the mask."),
        ("Holes:", "an adult cuts out the eyes and the mouth, and cuts the orange nose along its sides and bottom. It stays on at the top, so your nose can push it forward."),
        ("Fold", "the two sides and the two flaps back."),
        ("Glue", "the grey ends of straps A and B behind the flaps, with the coloured side of the straps outside. Let them dry."),
        ("Fit:", "cut the short slits in A, B and the end of C. Turn C until its end hooks into A. Hold the mask on, see which number of C reaches the slit of B, and cut only that one."),
        ("Wear it:", "hook C into B behind your head."), SAFE], build, draw_model)
    mc.main()
