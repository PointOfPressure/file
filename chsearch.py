# Alpha-beta search for the chess engine (see chengine.py for the encoding).
import chengine as E
from chengine import B, PL, K, W, VAL, UN, gen, make, unmake, att, Stop
from random import randint

ND = 0              # nodes searched
NX = 0              # node count at which to poll next
LIM = 0             # node budget
HOOK = None         # called while thinking; returns true to stop early
KL = [0] * 40       # killer move per ply
MOP = 0             # lone-king tables in use

def key(us):
    # Identifies a position for repetition checks.
    return bytes(B) + bytes((us, E.EP + 1, E.CR))

def legal(us):
    r = []
    o = us ^ 8
    i = us >> 3
    for m in gen(us, 0):
        make(m, us)
        if not att(K[i], o):
            r.append(m)
        unmake(m, us)
    return r

def poll():
    global NX
    NX = ND + 200
    if ND > LIM or (HOOK and HOOK(ND, LIM)):
        raise Stop

def qs(us, a, be, sc, d):
    # Quiescence: resolve captures before trusting the score.
    global ND
    ND += 1
    if sc >= be:
        return sc
    if sc > a:
        a = sc
    mv = gen(us, 1)
    if mv is None:
        return 29000
    if not mv or not d:
        return a
    mv.sort(reverse=True)
    lo = a - sc - 150
    for m in mv:
        if VAL[(m >> 18) & 7] < lo and m < 2097152:
            break
        g = make(m, us)
        v = -qs(us ^ 8, -be, -a, -(sc + g), d - 1)
        unmake(m, us)
        if v > a:
            if v >= be:
                return v
            a = v
    return a

def ab(us, d, a, be, sc, ply, nul):
    global ND
    o = us ^ 8
    chk = att(K[us >> 3], o)
    if chk and ply < 10:
        d += 1
    if d <= 0:
        return qs(us, a, be, sc, 5)
    ND += 1
    if ND > NX:
        poll()
    if nul and d > 2 and sc >= be and not chk and not E.EG:
        e = E.EP
        E.EP = -1
        v = -ab(o, d - 3, -be, 1 - be, -sc, ply + 1, 0)
        E.EP = e
        if v >= be:
            return be
    mv = gen(us, 0)
    if mv is None:
        return 29000
    k = KL[ply]
    if k in mv:
        mv.remove(k)
        mv.append(k | 32768)
    mv.sort(reverse=True)
    fut = d == 1 and not chk and sc + 250 <= a
    best = -30000
    n = 0
    for m in mv:
        if m < 262144 and fut:
            return a if best < a else best
        g = make(m, us)
        if n > 2 and d > 2 and m < 32768 and not chk:
            v = -ab(o, d - 2, -a - 1, -a, -(sc + g), ply + 1, 1)
            if v > a:
                v = -ab(o, d - 1, -be, -a, -(sc + g), ply + 1, 1)
        else:
            v = -ab(o, d - 1, -be, -a, -(sc + g), ply + 1, 1)
        unmake(m, us)
        n += 1
        if v > best:
            best = v
            if v > a:
                if v >= be:
                    if m < 262144:
                        KL[ply] = m & 32767
                    return v
                a = v
    if best < -28000:
        return ply - 20000 if chk else 0
    return best

def score(us):
    # Static evaluation from the side of `us`.
    v = 0
    for s in range(64):
        p = B[s]
        if p:
            v += W[p][s] if p & 8 == us else -W[p][s]
    return v

def phase(us):
    # Pick evaluation tables for this stage of the game.
    global MOP
    npm = 0
    for s in range(64):
        t = B[s] & 7
        if 1 < t < 6:
            npm += VAL[t]
    lone = -1
    for i in (0, 1):
        if len(PL[i]) == 1 and len(PL[1 - i]) > 1:
            lone = i
    eg = 1 if npm <= 2600 else 0
    if eg != E.EG or MOP or lone >= 0:
        E.tables(eg)
        MOP = 0
    if lone >= 0:
        # Drive the bare king to the edge and bring our king up to it.
        MOP = 1
        ks = K[lone]
        wk = W[6 + 8 * lone]
        sk = W[14 - 8 * lone]
        for s in range(64):
            f = s & 7
            r = s >> 3
            wk[s] = 30 * min(f, 7 - f, r, 7 - r)
            sk[s] = -12 * max(abs(f - (ks & 7)), abs(r - (ks >> 3)))

def think(us, limit, maxd, noise, moves, seen):
    # Choose a move.  moves: legal moves; seen: keys of earlier positions.
    # noise > 0 blurs the scores so weaker levels make human-like mistakes.
    global ND, NX, LIM
    ND = 0
    NX = 0
    LIM = limit
    phase(us)
    sc = score(us)
    o = us ^ 8
    order = list(moves)
    order.sort(reverse=True)
    best = order[0]
    val = 0
    cur = None
    snap = (list(B), list(PL[0]), list(PL[1]), (K[0], K[1]), E.EP, E.CR, len(UN))
    for i in range(40):
        KL[i] = 0
    try:
        for d in range(1, maxd + 1):
            a = -30000
            cur = None
            for m in order:
                g = make(m, us)
                if key(o) in seen:
                    v = 0
                else:
                    v = -ab(o, d - 1, -30000, 30000 if noise else -a, -(sc + g), 1, 1)
                unmake(m, us)
                if noise:
                    v += randint(-noise, noise)
                if v > a:
                    a = v
                    cur = m
            best = cur
            val = a
            cur = None
            order.remove(best)
            order.insert(0, best)
            if a > 19000 or a < -19000 or len(order) == 1:
                break
    except (Stop, RuntimeError, MemoryError):
        for i in range(64):
            B[i] = snap[0][i]
        PL[0] = snap[1]
        PL[1] = snap[2]
        K[0], K[1] = snap[3]
        E.EP = snap[4]
        E.CR = snap[5]
        while len(UN) > snap[6]:
            UN.pop()
        if cur is not None:
            best = cur
    return best, val
