"""Plays each bot level against the one above it, to check the ladder is in order.

    python3 tools/ladder.py [GAMES]
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import chrules as R


def match(lo, games):
    """Points scored by level lo+1 against level lo (both counted from 0)."""
    pts = 0.0
    for g in range(games):
        R.new()
        upper_white = g % 2 == 0
        while not R.state and len(R.log) < 240:
            R.play(R.bot(lo + 1 if (R.side == 0) == upper_white else lo))
        if R.state == 1:
            pts += 1.0 if (R.side == 8) == upper_white else 0.0
        else:
            pts += 0.5
    return pts


if __name__ == "__main__":
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    for lo in range(4):
        random.seed(11 + lo)
        print("level %d vs level %d: %.1f / %d" % (lo + 2, lo + 1, match(lo, games), games))
