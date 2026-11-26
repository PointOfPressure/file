"""Chess piece models and a small software renderer.

Each piece is an implicit solid (negative inside) built from a lathe profile
plus a few extras.  render() ray-marches it with an orthographic camera and
returns a lit greyscale image with coverage, which makeart.py scales down
into the sprites the calculator draws.  Units: one board square = 1.0.
"""
import numpy as np


def lathe(profile):
    zs = np.array([p[0] for p in profile])
    rs = np.array([p[1] for p in profile])

    def f(x, y, z):
        r = np.interp(z, zs, rs, left=-1.0, right=-1.0)
        return np.hypot(x, y) - r
    return f


def ball(cz, r, sx=1.0, sz=1.0):
    def f(x, y, z):
        return (np.sqrt((x / (r * sx)) ** 2 + (y / (r * sx)) ** 2 + ((z - cz) / (r * sz)) ** 2) - 1.0) * r
    return f


def box(cz, hx, hy, hz):
    def f(x, y, z):
        return np.maximum(np.maximum(np.abs(x) - hx, np.abs(y) - hy), np.abs(z - cz) - hz)
    return f


def union(*fs):
    def f(x, y, z):
        v = fs[0](x, y, z)
        for g in fs[1:]:
            v = np.minimum(v, g(x, y, z))
        return v
    return f


def cut(a, b):
    def f(x, y, z):
        return np.maximum(a(x, y, z), -b(x, y, z))
    return f


def foot(r, h=1.0):
    """Shared turned base: returns profile points up to the stem."""
    return [(0, r), (0.05 * h, r + 0.012), (0.10 * h, r - 0.01), (0.135 * h, r - 0.085),
            (0.19 * h, r - 0.10), (0.24 * h, r - 0.14)]


def pawn():
    body = lathe(foot(0.27) + [(0.42, 0.085), (0.47, 0.08), (0.49, 0.155), (0.525, 0.155), (0.545, 0.09), (0.56, 0.0)])
    return union(body, ball(0.67, 0.135))


def rook():
    body = lathe(foot(0.31) + [(0.66, 0.165), (0.70, 0.245), (0.75, 0.245), (0.77, 0.215), (0.79, 0.25),
                               (0.99, 0.25), (0.991, 0.0)])

    def slots(x, y, z):
        a = np.arctan2(y, x)
        inner = np.hypot(x, y) - 0.155
        notch = 0.55 - np.cos(6 * a + 0.5)
        top = 0.90 - z
        return np.maximum(top, np.minimum(inner, notch * 0.2))
    return cut(body, slots)


def bishop():
    body = lathe(foot(0.29) + [(0.52, 0.095), (0.68, 0.085), (0.705, 0.165), (0.74, 0.165), (0.765, 0.095),
                               (0.78, 0.10), (0.80, 0.0)])
    mitre = ball(0.94, 0.14, 1.0, 1.42)

    def slit(x, y, z):
        d = np.abs((x - 0.03) * 0.64 + (z - 0.99) * 0.77) - 0.017
        return np.maximum(d, 0.0 - x * 1.0 - 0.02)
    return union(body, cut(mitre, slit), ball(1.165, 0.042))


def queen():
    body = lathe(foot(0.32) + [(0.56, 0.115), (0.82, 0.10), (0.845, 0.185), (0.885, 0.185), (0.91, 0.12),
                               (0.94, 0.125), (1.13, 0.215), (1.20, 0.215), (1.201, 0.0)])

    def scallop(x, y, z):
        a = np.arctan2(y, x)
        wave = 1.14 + 0.06 * (0.5 + 0.5 * np.cos(8 * a)) - z
        return np.maximum(wave, 0.10 - np.hypot(x, y))
    dome = ball(1.13, 0.15, 1.0, 0.75)
    return union(cut(body, scallop), dome, ball(1.27, 0.05))


def king():
    body = lathe(foot(0.33) + [(0.60, 0.12), (0.90, 0.105), (0.925, 0.195), (0.965, 0.195), (0.99, 0.125),
                               (1.02, 0.13), (1.19, 0.205), (1.23, 0.19), (1.26, 0.10), (1.275, 0.0)])
    cross = union(box(1.40, 0.048, 0.04, 0.15), box(1.42, 0.135, 0.04, 0.048))
    return union(body, cross)


HORSE = [(-0.21, 0.22), (-0.215, 0.40), (-0.20, 0.58), (-0.155, 0.76), (-0.09, 0.90), (-0.03, 0.985),
         (-0.005, 1.08), (0.045, 1.0), (0.075, 0.955), (0.14, 0.90), (0.215, 0.80), (0.285, 0.69),
         (0.30, 0.625), (0.275, 0.565), (0.215, 0.555), (0.15, 0.60), (0.095, 0.625), (0.065, 0.56),
         (0.09, 0.47), (0.15, 0.36), (0.20, 0.22)]


def poly_sdf(pts):
    p = np.array(pts)
    a = p
    b = np.roll(p, -1, axis=0)

    def d(x, z):
        px = x[..., None]
        pz = z[..., None]
        ex = b[:, 0] - a[:, 0]
        ez = b[:, 1] - a[:, 1]
        wx = px - a[:, 0]
        wz = pz - a[:, 1]
        t = np.clip((wx * ex + wz * ez) / (ex * ex + ez * ez), 0, 1)
        dist = np.sqrt(np.min((wx - ex * t) ** 2 + (wz - ez * t) ** 2, axis=-1))
        cross = ((a[:, 1] <= pz) != (b[:, 1] <= pz)) & (px < a[:, 0] + (pz - a[:, 1]) * ex / np.where(ez == 0, 1e-9, ez))
        inside = np.sum(cross, axis=-1) % 2 == 1
        return np.where(inside, -dist, dist)
    return d


def knight():
    base = lathe(foot(0.30) + [(0.26, 0.17), (0.27, 0.0)])
    d2 = poly_sdf(HORSE)

    def head(x, y, z):
        e = d2(x, z)
        thick = 0.125 - 0.05 * np.clip((z - 0.3) / 0.7, 0, 1)
        h = thick * np.sqrt(np.clip(-e / 0.07, 0, 1))
        return np.where(e < 0, np.abs(y) - h, np.hypot(e, np.abs(y)))
    eye = ball(0.0, 0.03)

    def eyes(x, y, z):
        return eye(x - 0.15, np.abs(y) - 0.085, z - 0.80)
    return union(base, cut(head, eyes))


PIECES = (("P", pawn), ("N", knight), ("B", bishop), ("R", rook), ("Q", queen), ("K", king))


def render(model, elev_deg, ppu, light=(-0.45, -0.55, 0.70)):
    """Returns (shade, alpha, origin) for a view tilted elev_deg above the board.

    origin is the pixel position of the centre of the piece's square.
    """
    e = np.radians(elev_deg)
    view = np.array([0.0, np.cos(e), -np.sin(e)])
    up = np.array([0.0, np.sin(e), np.cos(e)])
    w = int(1.0 * ppu)
    top = 1.70
    h = int((top + 0.5) * ppu)
    ox = w / 2.0
    oy = top * ppu
    px, py = np.meshgrid((np.arange(w) + 0.5 - ox) / ppu, (oy - np.arange(h) - 0.5) / ppu)
    sx = px
    sy = py * up[1] - 1.7 * view[1]
    sz = py * up[2] - 1.7 * view[2]
    t = np.zeros_like(px)
    hit = np.zeros(px.shape, bool)
    step = 0.006
    for _ in range(int(3.6 / step)):
        live = ~hit
        v = model(sx + 0 * t, sy + view[1] * t, sz + view[2] * t)
        hit |= live & (v < 0)
        t = np.where(hit, t, t + step)
    lo = t - step
    hi = t.copy()
    for _ in range(12):
        mid = (lo + hi) / 2
        inside = model(sx, sy + view[1] * mid, sz + view[2] * mid) < 0
        hi = np.where(inside, mid, hi)
        lo = np.where(inside, lo, mid)
    x, y, z = sx, sy + view[1] * hi, sz + view[2] * hi
    hit &= z > -0.002
    d = 0.004
    n = np.stack([model(x + d, y, z) - model(x - d, y, z), model(x, y + d, z) - model(x, y - d, z),
                  model(x, y, z + d) - model(x, y, z - d)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    lv = np.array(light) / np.linalg.norm(light)
    diff = np.clip(n @ lv, 0, 1)
    half = lv - view
    half /= np.linalg.norm(half)
    spec = np.clip(n @ half, 0, 1) ** 24
    rim = np.clip(n @ np.array([0.75, 0.2, 0.3]), 0, 1) * 0.10
    shade = 0.30 + 0.62 * diff + 0.35 * spec + rim
    return np.where(hit, shade, 0.0), hit.astype(float), (ox, oy)


def shadow_mask(elev_deg, ppu, shape, origin, radius, off=(0.07, 0.03)):
    """Coverage of a soft contact shadow on the board under a piece."""
    e = np.radians(elev_deg)
    h, w = shape
    px, py = np.meshgrid((np.arange(w) + 0.5 - origin[0]) / ppu, (origin[1] - np.arange(h) - 0.5) / ppu)
    gx = px - off[0]
    gy = py / max(np.sin(e), 1e-6) - off[1]
    return (np.hypot(gx, gy) < radius).astype(float)
