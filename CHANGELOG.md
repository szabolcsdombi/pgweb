# Changelog

## Unreleased

- Relative mouse mode: `pygame.mouse.set_relative_mode(True)` locks the pointer on the next click and sends relative motion.
- Named keys follow `event.key`, remapped keys like caps lock as escape arrive as the remapped key.
- Held keys release on blur and tab switch, keyup pairs with its keydown.
- `music.rewind` no longer starts playback, `pause` and `unpause` do nothing when not playing or not paused.

## 0.9.2

- Touch input: the first finger is the mouse, no scrolling or zooming on the canvas, drags past the edge keep tracking.
- `set_mode` ignores `OPENGL` and `vsync`, `gl_set_attribute` does nothing.
- `Clock.tick(framerate)` raises, use `tick()` and requestAnimationFrame.
- Docs on readthedocs and GitHub Pages.

## 0.9.1

- Mouse positions follow the `set_mode` size, `pgweb._extern_js` takes only `(pyodide, canvas)`.

## 0.9.0

- First release.
