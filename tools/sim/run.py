"""Run the calculator program on a desktop with scripted key presses.

    python3 tools/sim/run.py OUTDIR KEY [KEY ...]

KEY is a key name (up down left right ok exe del 0-3), a square such as e2
(moves the cursor there and presses OK), 'shot:NAME' to save OUTDIR/NAME.png,
'think:NAME' to save it while the bot thinks about its reply to the previous
key, 'mark:LABEL' to report how many pixels were drawn since the last mark,
or 'flip' to tell the square-to-arrows helper the board has been turned.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, ROOT]
import casioplot

CODES = {"up": 14, "down": 34, "left": 23, "right": 25, "ok": 24, "exe": 95, "del": 64,
         "0": 91, "1": 81, "2": 82, "3": 83}


class Cursor:
    """Turns square names into arrow presses, tracking the cursor."""

    def __init__(self, square="e2", flipped=False):
        self.f, self.r, self.flipped = ord(square[0]) - 97, int(square[1]) - 1, flipped

    def to(self, square):
        f, r = ord(square[0]) - 97, int(square[1]) - 1
        sign = -1 if self.flipped else 1
        dx, dy = (f - self.f) * sign, (r - self.r) * sign
        self.f, self.r = f, r
        return ["right" if dx > 0 else "left"] * abs(dx) + ["up" if dy > 0 else "down"] * abs(dy) + ["ok"]


def expand(items, cursor=None):
    cursor = cursor or Cursor()
    out = []
    for it in items:
        if ":" in it:
            out.append(it)
        elif it == "flip":
            cursor.flipped = not cursor.flipped
        elif it in CODES:
            out.append(CODES[it])
        else:
            out.extend(CODES[k] for k in cursor.to(it))
    return out


def run(items, outdir=None, scale=1):
    if outdir:
        os.makedirs(outdir, exist_ok=True)

    def shot(name, im):
        if outdir:
            if scale > 1:
                im = im.resize((im.width * scale, im.height * scale), 0)
            im.save(os.path.join(outdir, name + ".png"))
    casioplot.on_shot = shot
    casioplot.keys(items)
    try:
        runpy.run_path(os.path.join(ROOT, "chess.py"), run_name="chess")
    except casioplot.ScriptEnd:
        pass
    return casioplot.log


if __name__ == "__main__":
    for label, n in run(expand(sys.argv[2:]), sys.argv[1]):
        print("%-24s %6d px  ~%.2f s on device" % (label, n, n * 45e-6))
