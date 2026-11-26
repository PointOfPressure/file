"""Play the calculator engine against Stockfish to estimate each level's rating.

Every move is refereed by python-chess, so this also checks legality,
notation and game-end detection.  Usage:
    python3 tools/match.py LEVEL STOCKFISH_ELO GAMES [SEED] [STOCKFISH_SECONDS]

LEVEL counts from 0.  Stockfish gets 0.2 s a move unless told otherwise; its
rating limiter is calibrated for slower games, so give it a second or more
when measuring the top levels.
"""
import os
import random
import sys

import chess
import chess.engine

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import chengine as E
import chrules as R

SF = "/usr/games/stockfish"
SECONDS = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2


def to_uci(m, pr):
    u = R.sq((m >> 6) & 63) + R.sq(m & 63)
    return u + "nbrq"[pr - 2] if (m >> 12) & 7 == 5 else u


def from_uci(u):
    for m in R.legal():
        if R.sq((m >> 6) & 63) + R.sq(m & 63) == u[:4]:
            return m, ("nbrq".index(u[4]) + 2 if len(u) > 4 else 5)
    raise ValueError("engine does not list " + u)


def game(level, elo, bot_white, sf):
    R.new()
    ref = chess.Board()
    while not ref.is_game_over(claim_draw=True) and ref.fullmove_number < 200:
        assert sorted(to_uci(m, 5) for m in R.legal()) == sorted(
            x.uci() for x in ref.legal_moves if x.promotion in (None, chess.QUEEN)), ref.fen()
        if ref.turn == bot_white:
            m, pr = R.bot(level), 5
        else:
            m, pr = from_uci(sf.play(ref, chess.engine.Limit(time=SECONDS)).move.uci())
        want = ref.san(chess.Move.from_uci(to_uci(m, pr)))
        ref.push_uci(to_uci(m, pr))
        R.play(m, pr)
        assert R.log[-1][4] == want, (R.log[-1][4], want)
        assert bool(R.check) == ref.is_check()
        assert (R.state == 1) == ref.is_checkmate() and (R.state == 2) == ref.is_stalemate()
    res = ref.result(claim_draw=True)
    if res == "*":
        return 0.5
    return {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5}[res] if bot_white else {"1-0": 0.0, "0-1": 1.0, "1/2-1/2": 0.5}[res]


if __name__ == "__main__":
    level, elo, games = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    sf = chess.engine.SimpleEngine.popen_uci(SF)
    sf.configure({"UCI_LimitStrength": True, "UCI_Elo": elo})
    pts = 0.0
    for g in range(games):
        pts += game(level, elo, g % 2 == 0, sf)
    sf.quit()
    print("level %d (%s) vs Stockfish %d at %.1f s/move: %.1f / %d"
          % (level + 1, R.LEVELS[level][0], elo, SECONDS, pts, games))
