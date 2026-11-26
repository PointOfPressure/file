"""Move-generator check: perft counts against published values."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import chengine as E
import chsearch as S

CODE = {c: i + 1 for i, c in enumerate("PNBRQK")}

def load(fen):
    brd, stm, cas, ep = fen.split()[:4]
    rows = [0] * 64
    for r, row in enumerate(brd.split("/")):
        f = 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
            else:
                rows[(7 - r) * 8 + f] = CODE[ch.upper()] + (0 if ch.isupper() else 8)
                f += 1
    cr = sum(v for k, v in zip("KQkq", (1, 2, 4, 8)) if k in cas)
    e = -1 if ep == "-" else (ord(ep[0]) - 97) + 8 * (int(ep[1]) - 1)
    E.setup(rows, cr, e)
    return 0 if stm == "w" else 8

def perft(us, d):
    if d == 0:
        return 1
    n = 0
    for m in S.legal(us):
        if d == 1 and (m >> 12) & 7 == 5:
            n += 4          # the generator emits queen promotions only
            continue
        for pr in ((5, 4, 3, 2) if (m >> 12) & 7 == 5 else (5,)):
            E.PR = pr
            E.make(m, us)
            n += perft(us ^ 8, d - 1)
            E.unmake(m, us)
    E.PR = 5
    return n

CASES = [
    ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", (20, 400, 8902, 197281)),
    ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", (48, 2039, 97862)),
    ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", (14, 191, 2812, 43238, 674624)),
    ("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", (6, 264, 9467, 422333)),
    ("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", (44, 1486, 62379)),
    ("r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10", (46, 2079, 89890)),
]

if __name__ == "__main__":
    ok = True
    for fen, want in CASES:
        us = load(fen)
        snap = (E.B[:], sorted(E.PL[0]), sorted(E.PL[1]), E.K[:], E.EP, E.CR)
        got = tuple(perft(us, d + 1) for d in range(len(want)))
        same = snap == (E.B[:], sorted(E.PL[0]), sorted(E.PL[1]), E.K[:], E.EP, E.CR)
        good = got == want and same
        ok &= good
        print("ok  " if good else "FAIL", fen.split()[0][:30], got, "" if good else want)
    sys.exit(0 if ok else 1)
