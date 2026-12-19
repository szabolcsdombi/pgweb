# pgweb

pygame-ce in the browser with pyodide.
Surfaces, draw, transform, image, font, freetype, mask, sprite, event, key, mouse and a WebAudio mixer.
No window and no OpenGL from pygame: you present the surfaces yourself, for example with moderngl.

A drop-in replacement: install `pgweb`, keep writing `import pygame`.
Meant to be used until pygame-ce itself installs with micropip on Pyodide.

## Setup

```js
const pyodide = await loadPyodide()
await pyodide.loadPackage('micropip')
await pyodide.pyimport('micropip').install('pgweb==0.9.2')

const pgweb = pyodide.pyimport('pgweb')
eval(pgweb._extern_js)(pyodide, canvas)
```

Call it before `import pygame`.

## Porting

The browser owns the frame loop. A `while running:` loop freezes the page, run one frame per `requestAnimationFrame` instead:

```py
def frame():
    for event in pygame.event.get():
        ...
    dt = clock.tick() / 1000.0
    ...
```

```js
const frame = pyodide.globals.get('frame')
const loop = () => {
  frame()
  requestAnimationFrame(loop)
}
requestAnimationFrame(loop)
```

- `clock.tick()` without a framerate works, `clock.tick(60)` raises because waiting would block the browser.
- `set_mode` ignores `OPENGL` and `vsync`, `gl_set_attribute` does nothing. Get the OpenGL context from the canvas, for example with moderngl.
- Touch drives the mouse with the first finger.
- `pygame.mouse.set_relative_mode(True)` locks the pointer on the next click, motion events carry `rel`. Esc releases the lock, the next click locks again. The locking click is not sent to the game.

## Build

```sh
git submodule update --init
podman build . -o dist
```

`dist/` gets the sdist and the wasm wheel.

## Docs

```sh
podman build . -f docs/Containerfile -t pgweb-docs && podman run --rm -p 8000:80 pgweb-docs
```

Serves the docs with the live demo at http://127.0.0.1:8000/.
The demo installs the released pgweb with micropip, the same docs build on readthedocs and on GitHub Pages.

## License

- pgweb: LGPL-2.1, see `LICENSE`
- pygame-ce: LGPL-2.1
- SDL, SDL_image, SDL_ttf: zlib
- FreeType: FTL

The license texts are installed with the wheel in `pgweb/licenses`.
