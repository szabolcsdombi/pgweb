from js import pgAudio as _a
from pyodide.ffi import to_js

_init = False


def _load(f):
    if hasattr(f, "read"):
        return _a.load(to_js(f.read()))
    with open(f, "rb") as fh:
        return _a.load(to_js(fh.read()))


def init(*args, **kwargs):
    global _init
    _init = True


def pre_init(*args, **kwargs):
    pass


def quit():
    global _init
    _a.stopAll()
    _init = False


def get_init():
    return (44100, -16, 2) if _init else None


def stop():
    _a.stopAll()


def fadeout(time):
    _a.stopAll()


def pause():
    _a.ctx.suspend()


def unpause():
    _a.ctx.resume()


def get_busy():
    return _a.any()


def set_num_channels(count):
    pass


def get_num_channels():
    return 8


class Channel:
    def __init__(self, voice, sound):
        self._v = voice
        self._sound = sound

    def stop(self):
        _a.stop(self._v)

    def get_busy(self):
        return _a.busy(self._v)

    def set_volume(self, value, right=None):
        _a.volume(self._v, self._sound._vol * value)


class Sound:
    def __init__(self, file):
        self._s = _load(file)
        self._vol = 1.0
        self._voices = []

    def play(self, loops=0, maxtime=0, fade_ms=0):
        self._voices = [v for v in self._voices if _a.busy(v)]
        v = _a.play(self._s, loops, self._vol, 0)
        self._voices.append(v)
        return Channel(v, self)

    def stop(self):
        for v in self._voices:
            _a.stop(v)
        self._voices = []

    def fadeout(self, time):
        self.stop()

    def set_volume(self, value):
        self._vol = value
        for v in self._voices:
            _a.volume(v, value)

    def get_volume(self):
        return self._vol

    def get_length(self):
        return _a.length(self._s)


from pygame.mixer import music
