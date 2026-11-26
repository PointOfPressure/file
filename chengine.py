# Chess engine core for the fx-CG100 Python app (MicroPython 1.9.4).
# Squares: 0=a1 .. 63=h8.  Pieces: 1..6 = white P N B R Q K, 9..14 = black.
# Moves are ints: order<<15 | flag<<12 | from<<6 | to.
# Flags: 1 double push, 2 en passant, 3 castle short, 4 castle long, 5 promotion.

class Stop(Exception):
    pass

B = [0] * 64        # board
PL = [[], []]       # squares occupied by white / black
K = [4, 60]         # king squares
UN = []             # undo stack
EP = -1             # en passant target square
CR = 15             # castling rights: 1 WK, 2 WQ, 4 BK, 8 BQ
PR = 5              # piece a pawn promotes to
EG = 0              # endgame tables in use
KN = []
KG = []
RB = []
RR = []
RQ = []
PC = [[], []]       # pawn capture targets by colour
CM = [15] * 64      # castling rights kept after a move touches a square
W = [None] * 15     # piece-square values, from the owner's side
VAL = (0, 100, 320, 330, 500, 900, 0, 0)

def _steps(s, ds):
    r = []
    for dx, dy in ds:
        x = (s & 7) + dx
        y = (s >> 3) + dy
        if 0 <= x < 8 and 0 <= y < 8:
            r.append(y * 8 + x)
    return tuple(r)

def _rays(s, ds):
    r = []
    for dx, dy in ds:
        x = (s & 7) + dx
        y = (s >> 3) + dy
        l = []
        while 0 <= x < 8 and 0 <= y < 8:
            l.append(y * 8 + x)
            x += dx
            y += dy
        if l:
            r.append(tuple(l))
    return tuple(r)

def _init():
    dg = ((1, 1), (1, -1), (-1, 1), (-1, -1))
    st = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for s in range(64):
        KN.append(_steps(s, ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2))))
        KG.append(_steps(s, dg + st))
        RB.append(_rays(s, dg))
        RR.append(_rays(s, st))
        RQ.append(RB[s] + RR[s])
        PC[0].append(_steps(s, ((-1, 1), (1, 1))))
        PC[1].append(_steps(s, ((-1, -1), (1, -1))))
    for s, m in ((0, 13), (4, 12), (7, 14), (56, 7), (60, 3), (63, 11)):
        CM[s] = m

_init()
MT = (None, None, KN, RB, RR, RQ, KG)

# Piece-square tables: files a-d of ranks 1-8, mirrored onto e-h.
_T = ("0 0 0 0 5 10 10 -20 5 -5 -10 0 0 0 0 20 5 5 10 25 10 10 20 30 50 50 50 50 0 0 0 0",
      "-50 -40 -30 -30 -40 -20 0 5 -30 5 10 15 -30 0 15 20 -30 5 15 20 -30 0 10 15 -40 -20 0 0 -50 -40 -30 -30",
      "-20 -10 -10 -10 -10 5 0 0 -10 10 10 10 -10 0 10 10 -10 5 5 10 -10 0 5 10 -10 0 0 0 -20 -10 -10 -10",
      "0 0 0 5 -5 0 0 0 -5 0 0 0 -5 0 0 0 -5 0 0 0 -5 0 0 0 5 10 10 10 0 0 0 0",
      "-20 -10 -10 -5 -10 0 5 0 -10 5 5 5 -5 0 5 5 -5 0 5 5 -10 0 5 5 -10 0 0 0 -20 -10 -10 -5",
      "20 30 10 0 20 20 0 0 -10 -20 -20 -20 -20 -30 -30 -40 -30 -40 -40 -50 -30 -40 -40 -50 -30 -40 -40 -50 -30 -40 -40 -50",
      "0 0 0 0 0 0 0 0 5 5 5 5 15 15 15 15 30 30 30 30 50 50 50 50 80 80 80 80 0 0 0 0",
      "-50 -30 -30 -30 -30 -30 0 0 -30 -10 20 30 -30 -10 30 40 -30 -10 30 40 -30 -10 20 30 -30 -20 -10 0 -50 -40 -30 -20")

def tables(eg):
    # Build W for the middlegame (eg=0) or the endgame (eg=1).
    global EG
    EG = eg
    for p in range(1, 7):
        i = p - 1
        if eg and p == 1:
            i = 6
        if eg and p == 6:
            i = 7
        v = [int(x) for x in _T[i].split()]
        w = [0] * 64
        for s in range(64):
            f = s & 7
            if f > 3:
                f = 7 - f
            w[s] = VAL[p] + v[(s >> 3) * 4 + f]
        W[p] = w
        W[p + 8] = [w[s ^ 56] for s in range(64)]

tables(0)

def setup(rows, cr, ep):
    # rows: 64 piece codes from a1; resets all engine state.
    global EP, CR
    for s in range(64):
        B[s] = rows[s]
    PL[0] = [s for s in range(64) if B[s] and B[s] < 8]
    PL[1] = [s for s in range(64) if B[s] > 8]
    for s in range(64):
        if B[s] & 7 == 6:
            K[B[s] >> 3] = s
    while UN:
        UN.pop()
    EP = ep
    CR = cr

def att(s, by):
    # Is square s attacked by colour `by` (0 or 8)?
    b = B
    n = by | 2
    for t in KN[s]:
        if b[t] == n:
            return 1
    n = by | 1
    for t in PC[1 - (by >> 3)][s]:
        if b[t] == n:
            return 1
    n = by | 6
    for t in KG[s]:
        if b[t] == n:
            return 1
    n = by | 3
    q = by | 5
    for ray in RB[s]:
        for t in ray:
            p = b[t]
            if p:
                if p == n or p == q:
                    return 1
                break
    n = by | 4
    for ray in RR[s]:
        for t in ray:
            p = b[t]
            if p:
                if p == n or p == q:
                    return 1
                break
    return 0

def gen(us, co):
    # Pseudo-legal moves for colour us; co=1 gives captures and promotions
    # only.  Returns None when the enemy king can be taken.
    b = B
    mv = []
    add = mv.append
    i = us >> 3
    d = 8 - (us << 1)
    sr = 1 + 5 * i
    for s in PL[i]:
        p = b[s] & 7
        sh = s << 6
        a = (7 - p) << 15 | sh
        if p == 1:
            t = s + d
            pr = t > 55 or t < 8
            if not b[t]:
                if pr:
                    add(2117632 | sh | t)
                elif not co:
                    add(sh | t)
                    if s >> 3 == sr and not b[t + d]:
                        add(4096 | sh | t + d)
            for t in PC[i][s]:
                q = b[t]
                if q:
                    if q & 8 != us:
                        if q & 7 == 6:
                            return None
                        if pr:
                            add(2117632 | (q & 7) << 18 | a | t)
                        else:
                            add((q & 7) << 18 | a | t)
                elif t == EP:
                    add(270336 | a | t)
        elif p == 2 or p == 6:
            for t in MT[p][s]:
                q = b[t]
                if not q:
                    if not co:
                        add(sh | t)
                elif q & 8 != us:
                    if q & 7 == 6:
                        return None
                    add((q & 7) << 18 | a | t)
        else:
            for ray in MT[p][s]:
                for t in ray:
                    q = b[t]
                    if not q:
                        if not co:
                            add(sh | t)
                    else:
                        if q & 8 != us:
                            if q & 7 == 6:
                                return None
                            add((q & 7) << 18 | a | t)
                        break
    if CR and not co:
        k = 4 + 7 * us
        r = CR >> (us >> 2)
        o = us ^ 8
        if r & 1 and not (b[k + 1] or b[k + 2] or att(k, o) or att(k + 1, o)):
            add(12288 | k << 6 | k + 2)
        if r & 2 and not (b[k - 1] or b[k - 2] or b[k - 3] or att(k, o) or att(k - 1, o)):
            add(16384 | k << 6 | k - 2)
    return mv

def make(m, us):
    # Play move m; returns the material/position gain for the mover.
    global EP, CR
    s = (m >> 6) & 63
    t = m & 63
    f = (m >> 12) & 7
    b = B
    p = b[s]
    c = b[t]
    i = us >> 3
    UN.append(c | (EP + 1) << 4 | CR << 11)
    w = W[p]
    g = w[t] - w[s]
    if c:
        g += W[c][t]
        PL[1 - i].remove(t)
    b[t] = p
    b[s] = 0
    o = PL[i]
    o.remove(s)
    o.append(t)
    EP = -1
    if CR:
        CR &= CM[s] & CM[t]
    if p & 7 == 6:
        K[i] = t
    if f:
        if f == 1:
            EP = (s + t) >> 1
        elif f == 2:
            x = t - 8 + (us << 1)
            g += W[b[x]][x]
            b[x] = 0
            PL[1 - i].remove(x)
        elif f == 5:
            b[t] = us | PR
            g += W[us | PR][t] - w[t]
        else:
            x, y = (t + 1, t - 1) if f == 3 else (t - 2, t + 1)
            w = W[us | 4]
            g += w[y] - w[x]
            b[y] = b[x]
            b[x] = 0
            o.remove(x)
            o.append(y)
    return g

def unmake(m, us):
    global EP, CR
    s = (m >> 6) & 63
    t = m & 63
    f = (m >> 12) & 7
    u = UN.pop()
    c = u & 15
    EP = ((u >> 4) & 127) - 1
    CR = u >> 11
    b = B
    i = us >> 3
    p = b[t]
    if f == 5:
        p = us | 1
    b[s] = p
    b[t] = c
    o = PL[i]
    o.remove(t)
    o.append(s)
    if c:
        PL[1 - i].append(t)
    if p & 7 == 6:
        K[i] = s
    if f == 2:
        x = t - 8 + (us << 1)
        b[x] = 9 - us
        PL[1 - i].append(x)
    elif f == 3 or f == 4:
        x, y = (t + 1, t - 1) if f == 3 else (t - 2, t + 1)
        b[x] = b[y]
        b[y] = 0
        o.remove(y)
        o.append(x)
