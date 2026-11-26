"""Perspective used by the 3D board (mirrored by the integer maths in chdraw.py).

u runs across the board (0..8), v away from the viewer (0 = near edge, 8 = far).
"""
CX = 133            # screen x of the board's centre line
W0 = 30             # width of a square at the near edge, in pixels
YH = -430           # screen y of the vanishing line
YS = 612            # near edge sits at YH + YS
KD = 28             # depth constant: scale = KD / (KD + v)


def scale(v):
    return KD / (KD + v)


PIECE = 0.9         # pieces are drawn slightly under scale so they hide less


def ppu(j):
    """Pixels per model unit for a piece standing on row j (0 = nearest)."""
    return PIECE * W0 * scale(j + 0.5)


def x(u, v):
    return CX + (u - 4) * W0 * scale(v)


def y(v):
    return YH + YS * scale(v)
