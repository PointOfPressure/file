"""Regenerates the README screenshots in docs/ with the desktop simulator.

    python3 tools/shots.py
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(os.path.dirname(HERE), "docs")
ITALIAN = "e2 e4 e7 e5 g1 f3 b8 c6 f1 c4 f8 c5 c2 c3 g8 f6 d2 d4 e5 d4".split()
FRIEND = ["down", "right"]
RUNS = (
    ["shot:menu"],
    FRIEND + ["exe"] + ITALIAN + ["f3", "shot:board2d"],
    FRIEND + ["down", "down", "right", "exe"] + ITALIAN + ["f3", "shot:board3d"],
    FRIEND + ["exe"] + "e2 e4 e7 e5 f1 c4 b8 c6 d1 h5 g8 f6 h5 f7".split() + ["shot:mate"],
    # Against level 5 with a London set-up: a few book moves, then it has to think.
    ["exe", "d2", "d4", "think:t1", "g1", "f3", "think:t2", "c1", "f4", "think:t3", "e2", "e3", "think:t4",
     "f1", "d3", "think:t5", "c2", "c3", "think:t6", "b1", "d2", "think:t7", "h2", "h3", "think:t8"],
)

if __name__ == "__main__":
    os.makedirs(DOCS, exist_ok=True)
    tmp = tempfile.mkdtemp()
    for keys in RUNS:
        subprocess.run([sys.executable, os.path.join(HERE, "sim", "run.py"), tmp] + keys, check=True)
    names = sorted(os.listdir(tmp))
    think = [n for n in names if n.startswith("t")]
    for n in names:
        if n.startswith("t") and n != think[-1]:
            continue
        im = Image.open(os.path.join(tmp, n))
        out = "thinking.png" if n.startswith("t") else n
        im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(DOCS, out))
        print("docs/" + out)
