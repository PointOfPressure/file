# Chess for the Casio fx-CG100 Python app.  Run this file; it needs the other
# ch*.py files next to it.  Arrows move, OK/EXE selects, 0 opens the menu.
from casioplot import clear_screen, show_screen, getkey, set_pixel
from random import randint
import chrules as R
import chgfx as G
import chgfx3 as G3
import chui as U
from chengine import B, K

from chui import cfg, key, UP, DOWN, LEFT, RIGHT, OK, EXE, DEL, N0, N1, N2, N3

shown = [-1] * 64   # what is drawn on each square
sel = -1            # selected square
tg = {}             # target square -> move, for the selected piece
bot = -1            # colour the computer plays, or -1
bar = 0             # progress bar length


def px():
    return 270 if cfg[3] else 204


def name(c):
    if bot < 0:
        return "Black" if c else "White"
    return "Computer " + str(cfg[1] + 1) if c == bot else "You"


def panel(msg="", sub="", col=G.INK):
    # Right-hand panel: players, recent moves and a status line.
    x = px()
    top = 0 if G.flip else 8
    for i, c in ((0, top), (17, top ^ 8)):
        if i not in G.rows:
            G.chip(x, 4 + i * 10, c)
        G.row(x + 11, i, (0, name(c), G.INK if c == R.side and not R.state else G.MUTED))
    n = len(R.log)
    a = max(0, (n + 1) // 2 - 7)
    for i in range(7):
        j = (a + i) * 2
        if j < n:
            G.row(x, 2 + i, (0, str(a + i + 1) + ".", G.MUTED), (20, R.log[j][4], G.INK),
                  (62, R.log[j + 1][4] if j + 1 < n else "", G.INK))
        else:
            G.row(x, 2 + i)
    if R.state:
        w = "Black" if R.side == 0 else "White"
        msg = ("", "Checkmate", "Stalemate", "Draw", "Draw", "Draw")[R.state]
        sub = ("", w + " wins", "No legal moves", "By repetition", "Fifty-move rule", "Not enough material")[R.state]
        col = G.ACCENT
    elif not msg:
        msg = ("Black" if R.side else "White") + " to move"
        if R.check:
            sub = "Check"
    G.row(x, 10, (0, msg, col))
    G.row(x, 11, (0, sub, G.BAD if sub == "Check" else G.MUTED))
    G.row(x, 14, (0, "OK new game" if R.state else "0 menu   3 undo", G.MUTED))
    G.row(x, 15, (0, "" if R.state else "1 view    2 flip", G.MUTED))


def sync():
    # Redraw the squares whose piece or highlight changed, then show.
    for s in range(64):
        v = B[s] | G.st[s] << 4 | (s == G.cur) << 8 | (s in G.dots) << 9
        o = shown[s]
        if v != o:
            shown[s] = v
            if cfg[3]:
                G3.paint(*G3.box(s, (v ^ o) & 15))
            else:
                G.square2(s)
    show_screen()


def mark():
    # Work out the highlight of every square from the game state.
    for s in range(64):
        G.st[s] = 0
    if R.log:
        m = R.log[-1][0]
        G.st[(m >> 6) & 63] = G.st[m & 63] = 1
    if sel >= 0:
        G.st[sel] = 2
    for t in tg:
        if B[t]:
            G.st[t] = 3
    if R.check:
        G.st[K[R.side >> 3]] = 4
    G.dots = [t for t in tg if not B[t]]


def redraw():
    clear_screen()
    G.rows.clear()
    mark()
    if cfg[3]:
        G3.board3()
    else:
        G.board2()
    for s in range(64):
        shown[s] = B[s] | G.st[s] << 4 | (s == G.cur) << 8 | (s in G.dots) << 9
    panel()
    show_screen()


def pick(title, items):
    # List in the panel; returns the chosen index, or -1 for DEL.
    x = px()
    c = 0
    while 1:
        G.row(x, 2, (0, title, G.MUTED))
        for i in range(len(items)):
            G.row(x, 3 + i, (0, ">" if i == c else "", G.ACCENT), (9, items[i], G.ACCENT if i == c else G.INK))
        for i in range(3 + len(items), 9):
            G.row(x, i)
        show_screen()
        k = key()
        if k == UP or k == DOWN:
            c = (c + (1 if k == DOWN else len(items) - 1)) % len(items)
        elif k == OK or k == EXE:
            return c
        elif k == DEL or k == N0:
            return -1


def hook(nd, lim):
    # Called by the search: grow the progress bar; EXE or OK moves at once.
    global bar
    w = min(96, nd * 96 // lim)
    x = px()
    while bar < w:
        for y in (127, 128, 129):
            set_pixel(x + bar, y, G.ACCENT)
        bar += 1
    show_screen()
    return nd > 400 and getkey() in (OK, EXE)


def botmove():
    global bar
    bar = 0
    panel("Thinking", "EXE: move now")
    G.rect(px(), 127, 96, 3, (226, 228, 234))
    show_screen()
    m = R.bot(cfg[1], hook)
    G.rect(px(), 127, 96, 3, G.WHITE)
    R.play(m)


def takeback():
    R.undo()
    if bot >= 0 and R.side == bot:
        R.undo()


def move(m):
    pr = 5
    if (m >> 12) & 7 == 5:
        pr = 5 - pick("Promote to", ("Queen", "Rook", "Bishop", "Knight"))
        if pr > 5:
            return
    R.play(m, pr)


def game():
    # Play one game; returns 0 to quit the program, 1 for a new game.
    global sel, tg, bot
    try:
        from random import seed
        seed(U.ticks)
    except Exception:
        pass
    R.new()
    side = randint(0, 1) if cfg[2] == 2 else cfg[2]
    bot = (8 - side * 8) if cfg[0] == 0 else -1
    G.flip = side
    G.cur = 52 if side else 12
    sel = -1
    tg = {}
    redraw()
    while 1:
        if not R.state and R.side == bot:
            botmove()
            mark()
            panel()
            sync()
            continue
        k = key()
        d = -1 if G.flip else 1
        c = G.cur
        if k == UP and 0 <= c + 8 * d < 64:
            G.cur = c + 8 * d
        elif k == DOWN and 0 <= c - 8 * d < 64:
            G.cur = c - 8 * d
        elif k == RIGHT and 0 <= (c & 7) + d < 8:
            G.cur = c + d
        elif k == LEFT and 0 <= (c & 7) - d < 8:
            G.cur = c - d
        elif k == OK or k == EXE:
            if R.state:
                return 1
            if c in tg:
                m = tg[c]
                sel = -1
                tg = {}
                move(m)
            else:
                tg = {}
                for m in R.legal():
                    if (m >> 6) & 63 == c:
                        tg[m & 63] = m
                sel = c if tg else -1
        elif k == DEL:
            sel = -1
            tg = {}
        elif k == N0:
            i = pick("Menu", ("Resume", "Undo move", "Flip board", "2D view" if cfg[3] else "3D view", "New game", "Quit"))
            if i > 3:
                return 5 - i
            k = (N0, N3, N2, N1)[max(i, 0)]
        if k == N3:
            sel = -1
            tg = {}
            takeback()
        elif k == N1 or k == N2:
            if k == N1:
                cfg[3] ^= 1
            else:
                G.flip ^= 1
            redraw()
            continue
        mark()
        panel()
        sync()


def main():
    while 1:
        U.menu()
        if not game():
            break
    clear_screen()
    G.text(8, 8, "Thanks for playing.", G.MUTED)
    show_screen()


main()
