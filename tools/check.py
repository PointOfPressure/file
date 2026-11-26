"""Checks everything that can be checked without the calculator.

    python3 tools/check.py

1. Calculator limits: each program file fits the fx-CG100 editor (300 lines
   of 255 ASCII characters) and avoids syntax newer than MicroPython 1.9.4.
2. Move generator: perft counts; every opening-book line is legal.
3. 3D geometry: the integer maths in chgfx3.py matches tools/geom.py.
4. Scripted games on the desktop simulator, comparing the incremental
   screen updates against a full redraw, pixel for pixel.
5. The whole program under MicroPython with a calculator-sized heap
   (skipped when no `micropython` binary is installed).
"""
import ast
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ALLOWED = {"casioplot", "random", "math"}
MOVES = "e2 e4 e7 e5 g1 f3 b8 c6 f1 c4 f8 c5 e1 g1 g8 f6 d2 d4 e5 d4 e4 e5 d7 d5 e5 d6".split()
FRIEND = ["down", "right"]                      # start screen: opponent -> friend
VIEW3D = ["down", "down", "right"]              # ... then view -> 3D


def lint():
    files = sorted(glob.glob(os.path.join(ROOT, "*.py")))
    own = {os.path.basename(f)[:-3] for f in files}
    for path in files:
        name = os.path.basename(path)
        src = open(path, "rb").read()
        assert all(b < 127 for b in src), name + ": non-ASCII character"
        assert b"\t" not in src, name + ": tab character"
        lines = src.decode().split("\n")
        assert len(lines) - 1 <= 300, "%s: %d lines" % (name, len(lines) - 1)
        assert max(map(len, lines)) <= 255, name + ": line over 255 characters"
        assert len(name) <= 11, name + ": name longer than 8 characters"
        for node in ast.walk(ast.parse(src)):
            where = "%s:%d" % (name, getattr(node, "lineno", 0))
            assert not isinstance(node, (ast.JoinedStr, ast.NamedExpr, ast.Match, ast.AsyncFunctionDef, ast.Await)), \
                where + ": syntax MicroPython 1.9.4 does not have"
            assert not (isinstance(node, ast.Constant) and isinstance(node.value, int)
                        and abs(node.value) >= 1 << 30), where + ": integer beyond a small int"
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                mods = [node.module]
            else:
                continue
            for m in mods:
                assert m in ALLOWED or m in own, where + ": import of " + m
    return "%d files within the calculator's limits" % len(files)


def geometry():
    sys.path[:0] = [os.path.join(HERE, "sim"), ROOT, HERE]
    import chgfx3
    import geom
    assert list(chgfx3.YR) == [int(geom.y(v) + 0.5) for v in range(9)], "rank lines differ"
    assert len(chgfx3.ROW) == chgfx3.YR[0] - chgfx3.YR[8]
    for j in range(8):
        for i in range(8):
            x, y = chgfx3.centre(i, j)
            assert abs(x - geom.x(i + 0.5, j + 0.5)) <= 1 and abs(y - geom.y(j + 0.5)) <= 1, (i, j)
    return "3D projection matches tools/geom.py"


def scenario(name):
    """Runs in a child process: one scripted session, then assertions."""
    sys.path[:0] = [os.path.join(HERE, "sim")]
    import run as sim
    from PIL import ImageChops
    shots = {}
    out = tempfile.mkdtemp()

    def play(items):
        sim.run(sim.expand(items), out)
        for f in os.listdir(out):
            from PIL import Image
            shots[f[:-4]] = Image.open(os.path.join(out, f)).copy()
        shutil.rmtree(out)
        import chrules
        return chrules

    def same(a, b):
        assert ImageChops.difference(shots[a], shots[b]).getbbox() is None, "%s and %s differ" % (a, b)

    redraw = ["shot:inc", "2", "flip", "2", "flip", "shot:full"]
    if name in ("special2d", "special3d"):
        R = play(FRIEND + (VIEW3D if name == "special3d" else []) + ["exe"] + MOVES + redraw)
        assert [m[4] for m in R.log] == "e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6 d4 exd4 e5 d5 exd6".split(), R.log
        same("inc", "full")
    elif name == "mate":
        R = play(FRIEND + ["exe"] + "e2 e4 e7 e5 f1 c4 b8 c6 d1 h5 g8 f6 h5 f7".split() + redraw + ["3", "shot:undo"])
        assert R.state == 0 and R.log[-1][4] == "Nf6" and len(R.log) == 6, R.log
        same("inc", "full")
    elif name == "promote":
        R = play(FRIEND + VIEW3D + ["exe"] + "e2 e4 d7 d5 e4 d5 c7 c6 d5 c6 g8 f6 c6 b7 c8 d7 b7 a8".split()
                 + ["down", "down", "down", "ok"] + redraw)
        assert R.log[-1][4] == "bxa8=N", R.log
        same("inc", "full")
    elif name == "bot":
        # Level 2 (no opening book) in 3D: two moves each, then take one back.
        R = play(["down", "down", "left", "left", "left", "down", "down", "right", "exe"]
                 + ["e2", "e4", "d2", "d4"] + redraw + ["3"] + redraw)
        assert len(R.log) == 2 and R.side == 0, R.log
        same("inc", "full")
    print("ok")


def scenarios():
    names = ("special2d", "special3d", "mate", "promote", "bot")
    for n in names:
        r = subprocess.run([sys.executable, __file__, "--scenario", n], capture_output=True, text=True)
        assert r.stdout.strip().endswith("ok"), "%s failed:\n%s%s" % (n, r.stdout, r.stderr)
    return "%d scripted games, incremental drawing equals a full redraw" % len(names)


def perft():
    r = subprocess.run([sys.executable, os.path.join(HERE, "perft.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    return "perft counts match on %d positions" % r.stdout.count("ok")


def book():
    sys.path[:0] = [ROOT]
    import chrules as R
    import chsearch as S
    for line in R.BOOK:
        R.new()
        for i in range(0, len(line), 4):
            mv = [m for m in S.legal(R.side) if R.sq((m >> 6) & 63) + R.sq(m & 63) == line[i:i + 4]]
            assert len(mv) == 1, "book line %s: %s is not legal" % (line, line[i:i + 4])
            R.play(mv[0])
    return "%d opening lines are legal" % len(R.BOOK)


def micropython():
    exe = shutil.which("micropython")
    if not exe:
        return "skipped (no micropython binary)"
    r = subprocess.run([exe, "-X", "heapsize=400k", os.path.join("tools", "mpytest.py")], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0 and "pixels drawn" in r.stdout, r.stdout + r.stderr
    return "runs under MicroPython in a 400 KB heap (" + r.stdout.strip() + ")"


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--scenario":
        scenario(sys.argv[2])
        sys.exit(0)
    for step in (lint, perft, book, geometry, scenarios, micropython):
        print("%-12s %s" % (step.__name__, step()))
