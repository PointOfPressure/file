# Chess for the Casio fx-CG100

Chess that runs in the calculator's built-in Python app: no add-ins, no
jailbreak. Play the computer at eight levels or pass the calculator to a
friend, on a flat board or a 3D one.

![3D board](docs/board3d.png)
![2D board](docs/board2d.png)

All rules are in: castling, en passant, promotion (you pick the piece),
check, checkmate, stalemate, threefold repetition, the fifty-move rule and
insufficient material. Moves are listed in standard notation, and you can
take moves back.

## Install

1. Connect the calculator by USB and choose **USB Flash**.
2. Copy these ten files to the calculator's storage, all in the same place:
   `chess.py chui.py chrules.py chsearch.py chengine.py chgfx.py chgfx3.py
   chart2.py chart3.py chfont.py`
3. Eject the drive, open the **Python** app, then **Tools > File > Open**,
   pick `chess.py`, and **Tools > Run**.

It needs a calculator OS whose `casioplot` module has `getkey()`. If Python
reports that `getkey` cannot be imported, update the OS from Casio's site.

## Controls

| Key | Start screen | In a game |
| --- | --- | --- |
| Arrows | Choose a row, change its value | Move the cursor |
| OK | Change the value / start | Pick up a piece, then drop it on a marked square |
| EXE | Start the game | Same as OK; while the computer thinks, makes it move now |
| DEL | | Put the piece back |
| 0 | | Menu: undo, flip board, switch view, new game, quit |
| 1 | | Switch between 2D and 3D |
| 2 | | Flip the board |
| 3 | | Take back a move (yours and the reply, against the computer) |
| AC | Stops the program | Stops the program |

When a piece is picked up, the squares it can go to get a dot, and pieces it
can capture are tinted red. The last move is tinted yellow and a king in
check is red.

![Start screen](docs/menu.png)

## Levels

The computer is an alpha-beta engine with quiescence search, null-move
pruning, late-move reductions, killer moves and a 40-line opening book.
Levels 5 to 8 always play the best move they find and differ only in how
many positions they examine. Levels 1 to 4 look less far ahead and sometimes
"slip": they pick a move from a one-move look with blurred scores, which
produces the kind of mistake a person makes rather than a random one.

| Level | Name | How it plays | Rough rating | Thinks for (estimate) |
| --- | --- | --- | --- | --- |
| 1 | Beginner | One move ahead, badly blurred | | instant |
| 2 | Novice | Two moves ahead, slips on most moves | | about a second |
| 3 | Casual | Two moves ahead, slips on one move in three | 1200 | a second or two |
| 4 | Improver | Three moves ahead, slips now and then | 1400 | a few seconds |
| 5 | Club | 3,000 positions a move | 1500 | 5 to 10 seconds |
| 6 | Strong | 9,000 positions a move | 1650 | 15 to 30 seconds |
| 7 | Expert | 25,000 positions a move | 1850 | about a minute |
| 8 | Maximum | 70,000 positions a move | 2000 | a few minutes |

Where the ratings come from: matches against Stockfish 16 held to a fixed
rating with its `UCI_Elo` setting, every move refereed by python-chess
(`tools/match.py`).

| Level | Opponent | Score |
| --- | --- | --- |
| 3 | Stockfish 1320 | 30 / 80 |
| 4 | Stockfish 1320 | 31.5 / 50 |
| 5 | Stockfish 1320 | 23.5 / 30 |
| 5 | Stockfish 1500 | 13.5 / 30 |
| 6 | Stockfish 1500 | 19.5 / 30 |
| 6 | Stockfish 1700 | 15.5 / 30 |
| 7 | Stockfish 1700 | 20.5 / 30 |
| 7 | Stockfish 1900 | 16.5 / 30, then 9 / 20 with Stockfish on 1 s a move |
| 8 | Stockfish 1900 | 17.5 / 30 |
| 8 | Stockfish 2100 | 17 / 30, then 12 / 20 with Stockfish on 1 s a move |

Stockfish had 0.2 seconds a move. Its limiter is calibrated for slower
games, so the top two levels were run again with Stockfish on a full second;
the scores stayed in the same range.

Stockfish's limiter stops at 1320, so levels 1 and 2 are not rated. Instead
each level was played against the one above it (`tools/ladder.py`, 40 games
each): level 2 beat level 1 by 33.5 to 6.5, level 3 beat level 2 by 32 to 8,
and level 4 beat level 3 by 31 to 9.

Read the ratings as give or take 100 points. The samples are small, and
they are on Stockfish's scale, which follows computer rating lists rather
than over-the-board human ratings.

Two limits worth knowing:

- **This is not a master-strength engine, and Python on this calculator
  cannot run one.** The interpreter gets through a few hundred positions a
  second. Level 8 should beat most club players; a strong one will beat it.
  Anything much stronger needs native code, which the fx-CG100 does not
  officially allow.
- **The thinking times are estimates.** The Python app has no clock, so the
  levels are set by how many positions the engine examines, not by seconds,
  and they have not been timed on a real calculator. If a level is too slow,
  press EXE to make it play the best move found so far.

![Computer thinking](docs/thinking.png)

## Tested on a simulator, not on hardware

This has not yet been run on a real fx-CG100. It was developed against
Casio's published documentation for the Python app (MicroPython 1.9.4, the
384 x 192 `casioplot` screen, the `getkey()` key codes) and checked with
`python3 tools/check.py`:

- every file fits the calculator's editor (300 lines of 255 ASCII
  characters) and avoids syntax newer than MicroPython 1.9.4;
- the move generator matches published perft counts on six positions;
- scripted games covering castling, en passant, under-promotion, checkmate,
  undo and bot play run on a desktop stand-in for `casioplot`, and after
  each one the incrementally updated screen is compared pixel for pixel
  with a full redraw;
- the whole program runs under desktop MicroPython in a 400 KB heap (the
  calculator's is about 1 MB), though that is MicroPython 1.22, not 1.9.4;
- every move in the rating matches was refereed by python-chess for
  legality, notation and game-end detection.

What that cannot show is the real speed, or how `getkey()` behaves when a
key is held. If something is off on your calculator, the key codes are at
the top of `chui.py` and the level settings at the top of `chrules.py`.

## Files

| File | What it holds |
| --- | --- |
| `chess.py` | The game screen and main loop. Run this one. |
| `chui.py` | Key input and the start screen |
| `chrules.py` | Game state, notation, results, opening book, levels |
| `chsearch.py` | Search and evaluation |
| `chengine.py` | Board, move generation, making and unmaking moves |
| `chgfx.py`, `chgfx3.py` | Text, the 2D board and the 3D board |
| `chart2.py`, `chart3.py`, `chfont.py` | Generated sprites and fonts |
| `tools/` | Desktop-only: art pipeline, simulator, tests, rating matches |

The pieces are modelled once as solids of revolution in `tools/models.py`,
ray-traced, and scaled down to pixel sprites by `tools/makeart.py`: a side
view for the 2D set, and a tilted view at eight sizes, one per rank, for the
3D set. The small font is hand-drawn (`tools/font.py`); the title lettering
is rasterised from DejaVu Sans Bold.

```sh
python3 tools/check.py                       # all tests (needs Pillow, numpy)
python3 tools/makeart.py                     # rebuild sprites and fonts
python3 tools/shots.py                       # rebuild the screenshots
python3 tools/sim/run.py out exe e2 e4 shot:a   # drive the simulator by hand
python3 tools/match.py 6 1900 30             # level 7 against Stockfish 1900
python3 tools/ladder.py                      # each level against the one above
```
