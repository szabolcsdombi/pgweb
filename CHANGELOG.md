# Changelog

## 0.9.2

- Touch input: the first finger is the mouse, no scrolling or zooming on the canvas, drags past the edge keep tracking.
- `set_mode` ignores `OPENGL` and `vsync`, `gl_set_attribute` does nothing.
- `Clock.tick(framerate)` raises, use `tick()` and requestAnimationFrame.
- Docs on readthedocs and GitHub Pages.

## 0.9.1

- Mouse positions follow the `set_mode` size, `pgweb._extern_js` takes only `(pyodide, canvas)`.

## 0.9.0

- First release.
