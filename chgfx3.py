# Perspective (3D) board.  Screen cells: i = column from the left, j = row
# from the viewer.  Everything is repainted through paint(), which redraws a
# rectangle back to front so pieces overlap correctly.
from casioplot import set_pixel
from chengine import B
import chgfx as G
import chart3

YR = (182, 161, 141, 123, 106, 89, 74, 60, 46)      # screen y of each rank line
ROW = []                                            # scanline -> row j
for _j in range(7, -1, -1):
    ROW.extend([_j] * (YR[_j] - YR[_j + 1]))
clip = [0, 0, 384, 192]
# Per row: the screen extent of any piece, relative to the square's centre.
EXT = []
for _j in range(7, -1, -1):
    _r = chart3.OFF[_j]
    EXT.append((min([o[0] for o in _r]), min([o[1] for o in _r]),
                max([o[0] + o[2] for o in _r]), max([o[1] + o[3] for o in _r])))


def cell(s):
    # Screen cell (i, j) of square s.
    if G.flip:
        return 7 - (s & 7), 7 - (s >> 3)
    return s & 7, s >> 3


def centre(i, j):
    return 133 + ((2 * i - 7) * 840 + 28 + j) // (57 + 2 * j), -430 + (68544 + 57 + 2 * j) // (114 + 4 * j)


def box(s, tall):
    # Screen rectangle of a square; tall also covers any piece standing on it.
    i, j = cell(s)
    t0 = YR[j] + 429
    t1 = YR[j + 1] + 430
    x0 = 133 + (5 * (i - 4) * (t0 if i < 4 else t1) + 51) // 102
    x1 = 133 + (5 * (i - 3) * (t1 if i < 4 else t0) + 51) // 102
    if tall:
        x, y = centre(i, j)
        e = EXT[j]
        return min(x0, x + e[0]), y + e[1], max(x1, x + e[2]), max(YR[j], y + e[3])
    return x0, YR[j + 1], x1, YR[j]


def cp(x, y, c):
    if clip[0] <= x < clip[2] and clip[1] <= y < clip[3]:
        set_pixel(x, y, c)


def line(y, xa, xb, bg):
    # Paint board scanline y between xa and xb; bg also fills the white around it.
    if y < 43 or y >= 190:
        if bg:
            for x in range(xa, xb):
                set_pixel(x, y, G.WHITE)
        return
    t = (y if y < 185 else 184) + 430
    xl = 133 + (51 - 20 * t) // 102
    xr = 133 + (20 * t + 51) // 102
    if bg:
        for x in range(xa, min(xb, xl - 4)):
            set_pixel(x, y, G.WHITE)
        for x in range(max(xa, xr + 4), xb):
            set_pixel(x, y, G.WHITE)
    if y < 46 or y >= 182:
        c = G.FRAME if y < 185 else G.SLAB
        for x in range(max(xa, xl - 4), min(xb, xr + 4)):
            set_pixel(x, y, c)
        return
    c = G.FRAME
    for x in range(max(xa, xl - 4), min(xb, xl)):
        set_pixel(x, y, c)
    for x in range(max(xa, xr), min(xb, xr + 4)):
        set_pixel(x, y, c)
    j = ROW[y - 46]
    x0 = xl
    for i in range(8):
        x1 = 133 + (5 * (i - 3) * t + 51) // 102
        if x1 > xa and x0 < xb:
            s = 63 - j * 8 - i if G.flip else j * 8 + i
            c = G.colour(s)
            for x in range(max(x0, xa), min(x1, xb)):
                set_pixel(x, y, c)
        x0 = x1


def marks(s):
    # Cursor outline and target dot for square s, inside the clip rectangle.
    i, j = cell(s)
    if s == G.cur:
        ya = YR[j + 1]
        yb = YR[j]
        for y in range(ya, yb):
            t = y + 430
            x0 = 133 + (5 * (i - 4) * t + 51) // 102
            x1 = 133 + (5 * (i - 3) * t + 51) // 102
            if y < ya + 2 or y >= yb - 2:
                for x in range(x0, x1):
                    cp(x, y, G.ACCENT)
            else:
                cp(x0, y, G.ACCENT)
                cp(x0 + 1, y, G.ACCENT)
                cp(x1 - 2, y, G.ACCENT)
                cp(x1 - 1, y, G.ACCENT)
    if s in G.dots and not B[s]:
        x, y = centre(i, j)
        c = G.DOT[1 - ((s ^ (s >> 3)) & 1)]
        y -= 2
        for n in ((3, 5, 6, 5, 3) if j < 4 else (2, 4, 4, 4, 2)):
            for d in range(-n, n + 1):
                cp(x + d, y, c)
            y += 1


def piece(s, x0, y0, x1, y1):
    # Draw the piece on square s, clipped to the rectangle.
    p = B[s]
    i, j = cell(s)
    x, y = centre(i, j)
    t = (p & 7) - 1
    ox, oy, w, h = chart3.OFF[7 - j][t]
    x += ox
    y += oy
    if x >= x1 or y >= y1 or x + w <= x0 or y + h <= y0:
        return
    pal = G.PB if p & 8 else G.PW
    c = G.colour(s)
    pal[71] = (c[0] * 3 // 4, c[1] * 3 // 4, c[2] * 3 // 4)
    spr = chart3.SPR[7 - j][t]
    if x >= x0 and y >= y0 and x + w <= x1 and y + h <= y1:
        G.blit(spr, x, y, pal)
        return
    xx = x
    for c in spr:
        if c > 64:
            if x0 <= xx < x1 and y >= y0:
                set_pixel(xx, y, pal[c])
            xx += 1
        elif c == 47:
            y += 1
            if y >= y1:
                return
            xx = x
        else:
            xx += c - 48


def paint(x0, y0, x1, y1, bg=1):
    # Repaint everything inside a screen rectangle.
    x0 = max(x0, 0)
    y0 = max(y0, 0)
    x1 = min(x1, 262)
    y1 = min(y1, 192)
    clip[0] = x0
    clip[1] = y0
    clip[2] = x1
    clip[3] = y1
    for y in range(y0, y1):
        line(y, x0, x1, bg)
    for s in G.dots:
        marks(s)
    if G.cur >= 0 and G.cur not in G.dots:
        marks(G.cur)
    for j in range(7, -1, -1):
        for i in range(8):
            s = 63 - j * 8 - i if G.flip else j * 8 + i
            if B[s]:
                piece(s, x0, y0, x1, y1)


def board3():
    # Full 3D board (expects a cleared screen).
    paint(0, 10, 262, 190, 0)
