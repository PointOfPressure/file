# Runs the whole program under MicroPython with a calculator-sized heap:
#     micropython -X heapsize=1000k tools/mpytest.py
# Plays an opening against the level 5 bot in both views, opens the menu,
# takes a move back and quits.  Prints pixel and memory totals.
import sys
import gc

sys.path.insert(0, "tools/sim/mpy")
sys.path.insert(0, ".")
import casioplot

U, D, L, R, OK, EXE, N0, N1, N2, N3 = 14, 34, 23, 25, 24, 95, 91, 81, 82, 83
casioplot.SCRIPT.extend([
    D, D, R, L, D, D, R,            # start screen: walk the options, pick the 3D view
    EXE,
    OK, U, U, OK,                   # e2-e4, then the bot replies
    N1,                             # back to 2D
    R, R, D, D, D, OK, U, U, L, OK,  # g1-f3
    N2, N2,                         # flip twice
    N0, D, OK,                      # menu: undo
    N0, D, D, D, D, D, OK,          # menu: quit
])
try:
    import chess
except SystemExit:
    pass
gc.collect()
print("pixels drawn", casioplot.pixels, "| peak heap", casioplot.peak, "| heap after", gc.mem_alloc())
