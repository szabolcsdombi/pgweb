from pygame.mixer import _a, _load

_s = None
_v = None
_vol = 1.0
_loops = 0
_paused_at = 0.0


def load(file, namehint=""):
    global _s
    stop()
    _s = _load(file)


def unload():
    global _s
    stop()
    _s = None


def play(loops=0, start=0.0, fade_ms=0):
    global _v, _loops
    stop()
    _loops = loops
    _v = _a.play(_s, loops, _vol, start)


def rewind():
    play(_loops)


def stop():
    global _v
    if _v is not None:
        _a.stop(_v)
    _v = None


def fadeout(time):
    stop()


def pause():
    global _paused_at
    _paused_at = _a.position(_v)
    stop()


def unpause():
    global _v
    _v = _a.play(_s, _loops, _vol, _paused_at)


def set_volume(volume):
    global _vol
    _vol = volume
    if _v is not None:
        _a.volume(_v, volume)


def get_volume():
    return _vol


def get_busy():
    return _v is not None and _a.busy(_v)


def get_pos():
    return int(_a.position(_v) * 1000) if _v is not None else -1
