# Drawing for the chess UI: text, panel rows and the flat (2D) board.
from casioplot import set_pixel
from chengine import B
import chfont
import chart2

WHITE = (255, 255, 255)
INK = (30, 32, 40)
MUTED = (128, 132, 144)
ACCENT = (32, 96, 208)
GOOD = (30, 140, 80)
BAD = (200, 50, 45)
FRAME = (104, 76, 54)
SLAB = (70, 50, 36)
# Square colours by highlight state: light then dark square.
# 0 plain, 1 last move, 2 selected, 3 capture target, 4 king in check
SQC = (((236, 217, 185), (174, 137, 104)), ((226, 214, 128), (178, 160, 78)), ((246, 236, 110), (206, 190, 62)),
       ((238, 168, 148), (196, 112, 92)), ((232, 96, 84), (204, 70, 60)))
DOT = ((150, 160, 130), (106, 104, 70))


def _pal(cols):
    return [None] * 65 + list(cols) + [None]

# Piece palettes: outline, five tones dark to light, then the board shadow.
PW = _pal(((46, 38, 30), (150, 132, 108), (186, 168, 142), (218, 203, 178), (240, 229, 208), (255, 250, 238)))
PB = _pal(((8, 8, 10), (34, 34, 40), (52, 52, 60), (74, 74, 84), (100, 100, 112), (140, 140, 152)))

X2 = 14             # left edge of the 2D board
Y2 = 3              # top edge of the 2D board
flip = 0            # 1 when black is at the bottom
cur = -1            # square under the cursor
st = [0] * 64       # highlight state per square
dots = []           # squares marked as move targets
rows = {}           # panel rows on screen: row -> (segments, width)


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_pixel(xx, yy, c)


def text(x, y, s, c=INK, f=chfont.SMALL):
    # Draw s with its top-left corner at (x, y); returns the x after it.
    for ch in s:
        for m in f.get(ch, ()):
            yy = y
            while m:
                if m & 1:
                    set_pixel(x, yy, c)
                m >>= 1
                yy += 1
            x += 1
        x += 1
    return x


def width(s, f=chfont.SMALL):
    n = 0
    for ch in s:
        n += len(f.get(ch, ())) + 1
    return n


def big(x, y, s, c=INK):
    return text(x, y, s, c, chfont.BIG)


def row(px, i, *segs):
    # Panel row i (10 px pitch) made of (dx, text, colour) segments; it is
    # repainted only when its content changes.
    old = rows.get(i)
    if old and old[0] == segs:
        return
    y = 4 + i * 10
    if old:
        rect(px, y, old[1], 9, WHITE)
    w = 0
    for dx, s, c in segs:
        w = max(w, text(px + dx, y, s, c) - px)
    rows[i] = (segs, w)


def blit(spr, x, y, pal):
    xx = x
    for c in spr:
        if c > 64:
            set_pixel(xx, y, pal[c])
            xx += 1
        elif c == 47:
            y += 1
            xx = x
        else:
            xx += c - 48


def chip(x, y, black):
    # Small colour swatch used next to a player's name.
    rect(x, y, 7, 7, INK)
    if not black:
        rect(x + 1, y + 1, 5, 5, WHITE)


def colour(s):
    # Background colour of square s in its current highlight state.
    return SQC[st[s]][1 - ((s ^ (s >> 3)) & 1)]


def square2(s):
    # Redraw one square of the 2D board.
    f = s & 7
    r = s >> 3
    if flip:
        f = 7 - f
        r = 7 - r
    x = X2 + f * 22
    y = Y2 + (7 - r) * 22
    rect(x, y, 22, 22, colour(s))
    if s == cur:
        for i in range(22):
            for k in (0, 1, 20, 21):
                set_pixel(x + i, y + k, ACCENT)
                set_pixel(x + k, y + i, ACCENT)
    p = B[s]
    if p:
        ox, oy = chart2.OFF[(p & 7) - 1]
        blit(chart2.SPR[(p & 7) - 1], x + ox, y + oy, PB if p & 8 else PW)
    elif s in dots:
        c = DOT[1 - ((s ^ (s >> 3)) & 1)]
        i = 8
        for n in (2, 4, 6, 6, 4, 2):
            for k in range(n):
                set_pixel(x + 11 - n // 2 + k, y + i, c)
            i += 1


def board2():
    # Full 2D board with coordinates (expects a cleared screen).
    for s in range(64):
        square2(s)
    for i in range(8):
        k = 7 - i if flip else i
        text(X2 - 9, Y2 + 8 + (7 - i) * 22, "12345678"[k], MUTED)
        text(X2 + 9 + i * 22, Y2 + 179, "abcdefgh"[k], MUTED)
