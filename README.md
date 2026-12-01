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
await pyodide.pyimport('micropip').install('pgweb==0.9.1')

const pgweb = pyodide.pyimport('pgweb')
eval(pgweb._extern_js)(pyodide, canvas)
```

Call it before `import pygame`.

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

Serves the docs with the live demo at http://localhost:8000/.
The demo installs the released pgweb with micropip, the same docs build on readthedocs and on GitHub Pages.

## License

pgweb is licensed under the LGPL-2.1, see `LICENSE`.
Copyright (c) 2026 Szabolcs Dombi for the code in this repository, the bundled projects keep their own copyright.

The wheel bundles pygame-ce (LGPL-2.1), SDL, SDL_image and SDL_ttf (zlib) and FreeType (FTL).
Their license texts are installed with the wheel in `pgweb/licenses`.

Games that load pgweb can use any license.
