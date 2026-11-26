# Game layer: move list, notation, results, opening book and bot levels.
import chengine as E
import chsearch as S
from chengine import B, PL, K
from random import randint

START = (4, 2, 3, 5, 6, 3, 2, 4, 1, 1, 1, 1, 1, 1, 1, 1) + (0,) * 32 + (9,) * 8 + (12, 10, 11, 13, 14, 11, 10, 12)

# name, search depth, node budget, slip chance (%), slip size, uses the book.
# A slip is a move chosen from a one-ply look with blurred scores: the kind of
# mistake a person makes.  From level 5 up the bot never slips.
LEVELS = (("Beginner", 1, 2000, 100, 180, 0),
          ("Novice", 2, 1000, 70, 120, 0),
          ("Casual", 2, 1500, 35, 80, 1),
          ("Improver", 3, 2000, 8, 60, 1),
          ("Club", 8, 3000, 0, 0, 1),
          ("Strong", 8, 9000, 0, 0, 1),
          ("Expert", 8, 25000, 0, 0, 1),
          ("Maximum", 8, 70000, 0, 0, 1))

BOOK = ("e2e4e7e5g1f3b8c6f1b5a7a6b5a4g8f6e1g1f8e7f1e1b7b5a4b3d7d6c2c3e8g8 "
        "e2e4e7e5g1f3b8c6f1b5g8f6e1g1f6e4d2d4e4d6b5c6d7c6d4e5d6f5 "
        "e2e4e7e5g1f3b8c6f1c4f8c5c2c3g8f6d2d3d7d6e1g1e8g8 "
        "e2e4e7e5g1f3b8c6f1c4g8f6d2d3f8e7e1g1e8g8 "
        "e2e4e7e5g1f3b8c6d2d4e5d4f3d4g8f6d4c6b7c6e4e5d8e7d1e2f6d5 "
        "e2e4e7e5g1f3g8f6f3e5d7d6e5f3f6e4d2d4d6d5f1d3 "
        "e2e4e7e5g1f3b8c6b1c3g8f6f1b5f8b4e1g1e8g8d2d3d7d6 "
        "e2e4e7e5b1c3g8f6f2f4d7d5f4e5f6e4g1f3f8e7 "
        "e2e4e7e5g1f3d7d6d2d4e5d4f3d4g8f6b1c3f8e7 "
        "e2e4c7c5g1f3d7d6d2d4c5d4f3d4g8f6b1c3a7a6c1e3e7e5d4b3c8e6 "
        "e2e4c7c5g1f3d7d6d2d4c5d4f3d4g8f6b1c3g7g6c1e3f8g7f2f3e8g8d1d2b8c6 "
        "e2e4c7c5g1f3b8c6d2d4c5d4f3d4g8f6b1c3e7e5d4b5d7d6 "
        "e2e4c7c5g1f3e7e6d2d4c5d4f3d4b8c6b1c3d8c7 "
        "e2e4c7c5g1f3b8c6f1b5g7g6e1g1f8g7f1e1e7e5 "
        "e2e4c7c5c2c3g8f6e4e5f6d5d2d4c5d4g1f3b8c6c3d4d7d6 "
        "e2e4e7e6d2d4d7d5b1c3g8f6c1g5f8e7e4e5f6d7g5e7d8e7 "
        "e2e4e7e6d2d4d7d5e4e5c7c5c2c3b8c6g1f3d8b6a2a3 "
        "e2e4e7e6d2d4d7d5b1d2g8f6e4e5f6d7f1d3c7c5c2c3b8c6g1e2 "
        "e2e4c7c6d2d4d7d5b1c3d5e4c3e4c8f5e4g3f5g6h2h4h7h6g1f3b8d7 "
        "e2e4c7c6d2d4d7d5e4e5c8f5g1f3e7e6f1e2c6c5 "
        "e2e4d7d5e4d5d8d5b1c3d5a5d2d4g8f6g1f3c7c6f1c4c8f5 "
        "e2e4d7d6d2d4g8f6b1c3g7g6g1f3f8g7f1e2e8g8e1g1 "
        "e2e4g8f6e4e5f6d5d2d4d7d6g1f3c8g4f1e2e7e6e1g1f8e7 "
        "d2d4d7d5c2c4e7e6b1c3g8f6c1g5f8e7e2e3e8g8g1f3h7h6g5h4b7b6 "
        "d2d4d7d5c2c4d5c4g1f3g8f6e2e3e7e6f1c4c7c5e1g1a7a6 "
        "d2d4d7d5c2c4c7c6g1f3g8f6b1c3d5c4a2a4c8f5e2e3e7e6f1c4f8b4 "
        "d2d4d7d5c2c4c7c6g1f3g8f6b1c3e7e6e2e3b8d7f1d3d5c4d3c4b7b5 "
        "d2d4d7d5c1f4g8f6e2e3c7c5c2c3b8c6g1f3e7e6b1d2f8d6 "
        "d2d4g8f6c2c4e7e6b1c3f8b4e2e3e8g8f1d3d7d5g1f3c7c5e1g1 "
        "d2d4g8f6c2c4e7e6g1f3b7b6g2g3c8b7f1g2f8e7e1g1e8g8 "
        "d2d4g8f6c2c4e7e6g2g3d7d5f1g2f8e7g1f3e8g8e1g1d5c4d1c2a7a6 "
        "d2d4g8f6c2c4g7g6b1c3f8g7e2e4d7d6g1f3e8g8f1e2e7e5e1g1b8c6 "
        "d2d4g8f6c2c4g7g6b1c3d7d5c4d5f6d5e2e4d5c3b2c3f8g7g1f3c7c5 "
        "d2d4g8f6c2c4c7c5d4d5e7e6b1c3e6d5c4d5d7d6e2e4g7g6 "
        "d2d4g8f6g1f3e7e6c1f4c7c5e2e3b8c6c2c3d7d5 "
        "d2d4f7f5g2g3g8f6f1g2e7e6g1f3f8e7e1g1e8g8c2c4d7d6 "
        "c2c4e7e5b1c3g8f6g1f3b8c6g2g3d7d5c4d5f6d5f1g2d5b6 "
        "c2c4c7c5g1f3g8f6b1c3b8c6g2g3g7g6f1g2f8g7e1g1e8g8 "
        "g1f3d7d5c2c4e7e6g2g3g8f6f1g2f8e7e1g1e8g8d2d4 "
        "g1f3g8f6c2c4e7e6b1c3d7d5d2d4f8e7").split()

side = 0            # colour to move: 0 white, 8 black
half = 0            # halfmove clock for the fifty-move rule
log = []            # (move, mover, old clock, promotion piece, notation)
keys = []           # position keys, one per position reached
line = ""           # moves so far in coordinate notation, for the book
state = 0           # 0 playing, 1 checkmate, 2 stalemate, 3 repetition, 4 fifty moves, 5 material
check = 0

def new():
    global side, half, line
    E.setup(START, 15, -1)
    side = 0
    half = 0
    line = ""
    while log:
        log.pop()
    while keys:
        keys.pop()
    keys.append(S.key(0))
    update()

def legal():
    return S.legal(side)

def sq(s):
    return "abcdefgh"[s & 7] + "12345678"[s >> 3]

def san(m, lg, pr):
    s = (m >> 6) & 63
    t = m & 63
    f = (m >> 12) & 7
    if f == 3:
        return "O-O"
    if f == 4:
        return "O-O-O"
    p = B[s] & 7
    x = "x" if B[t] or f == 2 else ""
    if p == 1:
        r = (sq(s)[0] if x else "") + x + sq(t)
        return r + "=" + "NBRQ"[pr - 2] if f == 5 else r
    r = "NBRQK"[p - 2]
    oth = [(n >> 6) & 63 for n in lg if n & 63 == t and (n >> 6) & 63 != s and B[(n >> 6) & 63] == B[s]]
    if oth:
        if not [o for o in oth if o & 7 == s & 7]:
            r += sq(s)[0]
        elif not [o for o in oth if o >> 3 == s >> 3]:
            r += sq(s)[1]
        else:
            r += sq(s)
    return r + x + sq(t)

def update():
    # Work out check and whether the game has ended.
    global state, check
    check = E.att(K[side >> 3], side ^ 8)
    state = 0
    if not S.legal(side):
        state = 1 if check else 2
    elif keys.count(keys[-1]) > 2:
        state = 3
    elif half > 99:
        state = 4
    elif len(PL[0]) + len(PL[1]) < 4:
        big = [s for s in PL[0] + PL[1] if B[s] & 7 in (1, 4, 5)]
        if not big:
            state = 5

def play(m, pr=5):
    # Play a legal move for the side to move.
    global side, half, line
    lg = S.legal(side)
    n = san(m, lg, pr)
    s = (m >> 6) & 63
    t = m & 63
    quiet = not B[t] and B[s] & 7 != 1
    E.PR = pr
    E.make(m, side)
    E.PR = 5
    line += sq(s) + sq(t)
    log.append([m, side, half, pr, n])
    half = half + 1 if quiet else 0
    side ^= 8
    keys.append(S.key(side))
    update()
    if state == 1:
        log[-1][4] += "#"
    elif check:
        log[-1][4] += "+"

def undo():
    global side, half, line
    if not log:
        return 0
    m, us, hf, pr, n = log.pop()
    E.unmake(m, us)
    keys.pop()
    line = line[:-4]
    side = us
    half = hf
    update()
    return 1

def book():
    n = len(line)
    c = [l[n:n + 4] for l in BOOK if len(l) > n and l.startswith(line)]
    if len(log) * 4 != n or not c:
        return None
    c = c[randint(0, len(c) - 1)]
    for m in S.legal(side):
        if sq((m >> 6) & 63) + sq(m & 63) == c:
            return m
    return None

def bot(lv, hook=None):
    # Pick a move for the side to move at level lv (0-7).
    nm, d, lim, slip, noise, bk = LEVELS[lv]
    if bk:
        m = book()
        if m is not None:
            return m
    S.HOOK = hook
    if randint(1, 100) <= slip:
        return S.think(side, 2000, 1, noise, S.legal(side), keys)[0]
    return S.think(side, lim, d, 0, S.legal(side), keys)[0]
