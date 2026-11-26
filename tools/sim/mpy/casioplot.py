# Minimal casioplot stand-in for running the program under MicroPython.
# No picture: it validates arguments, counts pixels and plays back keys.
import gc

SCRIPT = []         # key codes to deliver
ARM = 300
_idle = 0
_hold = 0
_key = 0
pixels = 0
peak = 0            # highest heap use seen at a show_screen()


def _ok(x, y, c):
    if type(x) is not int or type(y) is not int:
        raise TypeError("coordinates must be int")
    if len(c) != 3 or type(c[0]) is not int or type(c[1]) is not int or type(c[2]) is not int:
        raise TypeError("bad colour")
    if not (0 <= c[0] <= 255 and 0 <= c[1] <= 255 and 0 <= c[2] <= 255):
        raise ValueError("bad colour")


def set_pixel(x, y, color=(0, 0, 0)):
    global pixels, _idle
    _ok(x, y, color)
    pixels += 1
    _idle = 0


def get_pixel(x, y):
    return (255, 255, 255)


def clear_screen():
    global _idle
    _idle = 0


def show_screen():
    global _idle, peak
    _idle = 0
    peak = max(peak, gc.mem_alloc())


def draw_string(x, y, s, color=(0, 0, 0), size="medium"):
    _ok(x, y, color)


def getkey():
    global _idle, _hold, _key
    if _hold:
        _hold -= 1
        return _key if _hold >= 3 else 0
    _idle += 1
    if _idle < ARM:
        return 0
    if not SCRIPT:
        raise SystemExit
    _key = SCRIPT.pop(0)
    _hold = 6
    _idle = 0
    return _key
