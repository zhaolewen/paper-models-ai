"""Simple vortex-lattice calculation for paper gliders (small angles, straight wakes)."""
import numpy as np

def _seg(P, A, B):
    a, b = P - A, P - B; cr = np.cross(a, b); d = (cr**2).sum(-1); na, nb = np.linalg.norm(a, axis=-1), np.linalg.norm(b, axis=-1)
    k = ((B - A) * (a / na[..., None] - b / nb[..., None])).sum(-1) / (4*np.pi*np.maximum(d, 1e-9)); k[d < 1e-7] = 0
    return cr * k[..., None]

def lattice(sections, nc=5, ns=22):
    """sections: list of (y, xLE, chord, z of bottom at LE, incidence deg, camber line function) for the right half."""
    P = []
    ys = np.array([s[0] for s in sections]); th = np.linspace(0, np.pi/2, ns+1); Y = ys[0] + (ys[-1]-ys[0])*np.sin(th)
    f = lambda k, y: np.interp(y, ys, [s[k] for s in sections]); cam = sections[0][5]
    for sgn in (1, -1):
        for y0, y1 in zip(Y, Y[1:]):
            for i in range(nc):
                q = lambda y, t: np.array([f(1, y)+t*f(2, y), sgn*y, f(3, y)-t*f(2, y)*np.radians(f(4, y))])
                t0 = i/nc; a, b = q(y0, t0+.25/nc), q(y1, t0+.25/nc); ym = (y0+y1)/2; tc = t0+.75/nc
                e = 1e-3; slope = (cam(tc+e)-cam(tc-e))/(2*e) - np.radians(f(4, ym))
                dih = sgn*(f(3, y1)-f(3, y0))/(y1-y0)
                n = np.array([-slope, -dih, 1]); n /= np.linalg.norm(n)
                P.append((a if sgn > 0 else b, b if sgn > 0 else a, q(ym, tc), n))
    return P

def solve(surfaces, S, xref):
    """returns function alpha(deg) -> (CL, CM*c about xref, in length units)"""
    P = [p for s in surfaces for p in s]; A = np.array([p[0] for p in P]); B = np.array([p[1] for p in P]); C = np.array([p[2] for p in P]); N = np.array([p[3] for p in P])
    far = np.array([1e5, 0, 0]); c = C[:, None, :]
    V = _seg(c, A[None]+far, A[None]) + _seg(c, A[None], B[None]) + _seg(c, B[None], B[None]+far)
    M = (V * N[:, None, :]).sum(-1)
    def run(al):
        u = np.array([np.cos(np.radians(al)), 0, np.sin(np.radians(al))]); g = np.linalg.solve(M, -N @ u)
        L = 2*g*(B[:, 1]-A[:, 1]); x = (A[:, 0]+B[:, 0])/2
        return L.sum()/S, -(L*(x-xref)).sum()/S, [L[i:j].sum()/S for i, j in zip(np.cumsum([0]+[len(s) for s in surfaces]), np.cumsum([len(s) for s in surfaces]))]
    return run

def glider(W, T, S, mac, m, xm, xw, body=0., margin=.15, CL=.5):
    """balance of a glider: W and T are lists of lattice surfaces' sections, S wing area (mm2), m weight without clay (g)
    with its centre at xm, clay at xw, body = nose-up moment of the body / S per radian. Returns weights, points and speed."""
    run = solve([lattice(w, 4, 18) for w in W] + [lattice(t, 3, 12) for t in T], S, 0.)
    (l0, m0, _), (l1, m1, _) = run(0), run(4); d = np.radians(4); a = (l1-l0)/d
    np_ = -((m1-m0)/d + body)/a; al = (CL-l0)/a; xtrim = -(m0 + ((m1-m0)/d + body)*al)/CL
    xcg = np_ - margin*mac; w = m*(xm-xcg)/(xcg-xw); tot = m+w
    return dict(S=S, mac=mac, np=np_, m=m, xm=xm, al=np.degrees(al), xtrim=xtrim, cla=a, xcg=xcg, w=w, tot=tot, v=(2*tot*1e-3*9.81/(1.225*S*1e-6*CL))**.5)
