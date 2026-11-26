# Key input and the start screen.
from casioplot import clear_screen, show_screen, getkey
import chgfx as G
import chart3
from chrules import LEVELS

UP, DOWN, LEFT, RIGHT, OK, EXE, DEL = 14, 34, 23, 25, 24, 95, 64
N0, N1, N2, N3 = 91, 81, 82, 83
KEYS = (UP, DOWN, LEFT, RIGHT, OK, EXE, DEL, N0, N1, N2, N3)
OPTS = (("Opponent", ("Computer", "Friend")), ("Level", [n[0] for n in LEVELS]),
        ("Play as", ("White", "Black", "Random")), ("View", ("2D", "3D")))
# Ratings come from test matches against rating-limited Stockfish; the times
# are estimates, since the calculator has no clock to measure them with.
INFO = ("Still learning. Moves instantly.", "Misses threats. About a second.",
        "About 1200. A second or two.", "About 1400. A few seconds a move.",
        "About 1500. Roughly 5-10 s a move.", "About 1650. Roughly 15-30 s a move.",
        "About 1850. Roughly a minute a move.", "About 2000. A few minutes a move.")
cfg = [0, 4, 0, 0]  # opponent, level, colour, view
ticks = 0           # idle loops, used to seed the random numbers


def key():
    # Wait for one of our keys and return its code.
    global ticks
    k = 0
    while k not in KEYS:
        k = getkey()
        ticks += 1
    n = 0
    while n < 3000 and getkey() == k:
        n += 1
    return k


def opt(i, on, wipe=1):
    # Draw the value of start-screen row i.
    y = 66 + i * 17
    G.rect(18, y - 1, 3, 9, G.ACCENT if on else G.WHITE)
    if i == 4:
        G.text(28, y, "Start game", G.ACCENT if on else G.INK)
        return
    if wipe:
        G.rect(108, y, 132, 9, G.WHITE)
    live = cfg[0] == 0 or i != 1
    v = OPTS[i][1][cfg[i]]
    if i == 1:
        v = str(cfg[1] + 1) + "  " + v if live else "-"
    if on:
        G.text(108, y, "<", G.ACCENT)
        G.text(G.text(118, y, v) + 4, y, ">", G.ACCENT)
    else:
        G.text(118, y, v, G.INK if live else G.MUTED)


def info(wipe=1):
    if wipe:
        G.rect(28, 152, 230, 9, G.WHITE)
    if cfg[0] == 0:
        G.text(28, 152, INFO[cfg[1]], G.MUTED)


def menu():
    # Start screen; returns once the player chooses to start.
    clear_screen()
    G.big(28, 18, "Chess")
    G.text(28, 40, "fx-CG100", G.MUTED)
    G.rect(28, 54, 328, 1, (214, 217, 224))
    x = 268
    for p, pal in ((5, G.PW), (4, G.PB), (1, G.PW)):
        pal[71] = (226, 228, 232)
        o = chart3.OFF[7][p]
        G.blit(chart3.SPR[7][p], x + o[0], 49 + o[1], pal)
        x += 32
    G.text(28, 174, "Arrows: choose     OK: change     EXE: start", G.MUTED)
    cur = 4
    for i in range(5):
        if i < 4:
            G.text(28, 66 + i * 17, OPTS[i][0], G.MUTED)
        opt(i, i == cur, 0)
    info(0)
    while 1:
        show_screen()
        k = key()
        if k == EXE or (k == OK and cur == 4):
            return
        if k == UP or k == DOWN:
            old = cur
            cur = (cur + (1 if k == DOWN else 4)) % 5
            if cur == 1 and cfg[0]:
                cur = 2 if k == DOWN else 0
            opt(old, 0)
            opt(cur, 1)
        elif k in (LEFT, RIGHT, OK) and cur < 4:
            n = len(OPTS[cur][1])
            cfg[cur] = (cfg[cur] + (n - 1 if k == LEFT else 1)) % n
            opt(cur, 1)
            if cur == 0:
                opt(1, 0)
            if cur < 2:
                info()
