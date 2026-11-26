"""Desktop stand-in for the fx-CG100's casioplot module.

Same functions and the same 384x192 drawing screen, backed by a Pillow
image.  It is strict about argument types (the calculator only takes ints
and RGB tuples) and counts pixel writes so tests can estimate how long a
redraw takes on the real hardware.

Keys come from a script (see keys()).  A scripted key is only delivered
once the program is clearly waiting for input - many getkey() calls with no
drawing in between - so polls made while the bot is thinking see no key.
"""
from PIL import Image

W, H = 384, 192
ARM = 300           # idle getkey() calls before a scripted key is delivered

screen = Image.new("RGB", (W, H), (255, 255, 255))
shown = screen.copy()
_px = screen.load()
_script = []
_idle = 0
_hold = 0
_key = 0
_polls = 0          # lone getkey() calls since the last key: the bot is thinking
_think = None       # name of a pending 'think:' screenshot
pixels = 0          # set_pixel calls since the last reset
frames = 0          # show_screen calls
log = []            # (label, pixels) recorded by "mark:" script items
on_shot = None      # callback(name, image) for "shot:" script items


class ScriptEnd(SystemExit):
    """Raised from getkey() when the key script runs out."""


def keys(items):
    """Queue input: ints are key codes, 'shot:NAME' saves the visible screen,
    'think:NAME' (right after a key) saves it while the bot is thinking, and
    'mark:LABEL' logs the pixels drawn since the previous mark."""
    _script.extend(items)


def _check(x, y):
    if type(x) is not int or type(y) is not int:
        raise TypeError("coordinates must be int, got %r, %r" % (x, y))
    return 0 <= x < W and 0 <= y < H


def set_pixel(x, y, color=(0, 0, 0)):
    global pixels, _idle
    if len(color) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in color):
        raise TypeError("bad colour %r" % (color,))
    pixels += 1
    _idle = 0
    if _check(x, y):
        _px[x, y] = tuple(color)


def get_pixel(x, y):
    if _check(x, y):
        return _px[x, y]


def clear_screen():
    global _idle
    _idle = 0
    screen.paste((255, 255, 255), (0, 0, W, H))


def show_screen():
    global shown, frames, _idle
    _idle = 0
    frames += 1
    shown = screen.copy()


def draw_string(x, y, s, color=(0, 0, 0), size="medium"):
    from PIL import ImageDraw
    if size not in ("small", "medium", "large"):
        raise ValueError("bad size %r" % (size,))
    if _check(x, y):
        ImageDraw.Draw(screen).text((x, y), s, fill=tuple(color))


def getkey():
    global _idle, _hold, _key, _polls, _think, pixels
    if _hold:
        _hold -= 1
        return _key if _hold >= 3 else 0
    if _idle == 0:
        _polls += 1
        if _think and _polls >= 5 and on_shot:
            on_shot(_think, shown.copy())
            _think = None
    _idle += 1
    if _idle < ARM:
        return 0
    while _script and isinstance(_script[0], str):
        kind, name = _script.pop(0).split(":", 1)
        if kind == "shot" and on_shot:
            on_shot(name, shown.copy())
        elif kind == "mark":
            log.append((name, pixels))
            pixels = 0
    if not _script:
        raise ScriptEnd(0)
    _key = _script.pop(0)
    if _script and isinstance(_script[0], str) and _script[0].startswith("think:"):
        _think = _script.pop(0)[6:]
    _hold = 6
    _idle = 0
    _polls = 0
    return _key
