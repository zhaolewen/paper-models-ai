"""Small helpers shared by the vehicle models (drawing tools live in winter-castle/make_castle.py)."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "winter-castle"))
import make_castle as mc
from make_castle import poly, place, Part, Page, proj, CAM

def circle(cx, cy, r, n=36):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def sub(a, b): return tuple(p - q for p, q in zip(a, b))
def norm(a):
    l = math.hypot(*a); return tuple(p / l for p in a)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

class Scene:
    """Draws flat faces in 3D; the model can be turned about the vertical axis."""
    def __init__(self, pen, X, Y, S, turn, ink):
        self.pen, self.X, self.Y, self.S, self.t, self.ink = pen, X, Y, S, math.radians(turn), ink
    def rot(self, p):
        c, s = math.cos(self.t), math.sin(self.t); return (p[0]*c - p[1]*s, p[0]*s + p[1]*c, p[2])
    def pt(self, p):
        q = proj(self.rot(p)); return self.X + self.S * q[0], self.Y + self.S * q[1]
    def face(self, o, u, v, outline, art, both=False):
        n = self.rot(cross(u, v)); facing = sum(a*b for a, b in zip(n, CAM)) > 0
        if not facing:
            if not both: return
            art = [poly(outline, fill="#FFFFFF", stroke=None)]
        f = lambda x, y: self.pt(tuple(o[k] + x*u[k] + y*v[k] for k in range(3)))
        sh = .8 + .2 * max(0, sum(a*b for a, b in zip(n, (-.35, -.75, .56))))
        self.pen.art(art, f, sh); self.pen.art([poly(outline, stroke=self.ink, w=.25)], f)
    def line(self, a, b, col, w):
        self.pen.art([poly([a, b], stroke=col, w=w, closed=False)], lambda *p: self.pt(p))
