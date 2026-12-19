pgweb
-----

`pygame-ce <https://pyga.me/>`_ in the browser with `Pyodide <https://pyodide.org/>`_.
Made for simple pygame games: write the game with pygame-ce on desktop, ship it as a web page.

pgweb is a drop-in replacement: it installs as ``pgweb`` and you keep writing ``import pygame``.
It is meant to be used until pygame-ce itself installs with micropip on Pyodide.

.. code:: js

    await pyodide.pyimport('micropip').install('pgweb==0.9.2')

- Surfaces, draw, transform, image, font, freetype, mask, sprite, event, key, mouse and a WebAudio mixer.
- The pygame-ce API, see the `pygame-ce docs <https://pyga.me/docs/>`_.
- No window and no OpenGL from pygame: you present the surfaces yourself, for example with `moderngl <https://moderngl.readthedocs.io/>`_.

Live demo
=========

A pygame surface drawn every frame and shown with moderngl and WebGL2. Arrows move, clicks count.

.. raw:: html

    <div class="demo">
        <canvas id="demo" width="1920" height="1080"></canvas>
        <button id="demo-play">&#9654; Run the demo</button>
    </div>
    <script type="module">
        const play = document.getElementById('demo-play');
        await new Promise((resolve) => play.addEventListener('click', resolve, { once: true }));
        play.disabled = true;
        play.textContent = 'Loading...';
        try {
            const { loadPyodide } = await import('https://cdn.jsdelivr.net/pyodide/v314.0.3/full/pyodide.mjs');
            const pyodide = await loadPyodide();
            await pyodide.loadPackage('micropip');
            await pyodide.pyimport('micropip').install(['pgweb==0.9.2', 'moderngl==6.0.1b2']);

            const canvas = document.getElementById('demo');
            eval(pyodide.pyimport('pgweb')._extern_js)(pyodide, canvas);
            const gl = canvas.getContext('webgl2', { alpha: true, depth: false, stencil: false, antialias: false });
            pyodide._module.mergeLibSymbols(eval(pyodide.pyimport('moderngl')._extern_gl)(pyodide._module, gl));

            pyodide.runPython(await (await fetch(new URL('examples/hello.py', document.baseURI), { cache: 'no-cache' })).text());
            const app = pyodide.globals.get('app');
            play.remove();

            const step = 1000 / 60;
            let last = performance.now();
            let pending = 0;
            const loop = (time) => {
                pending = Math.min(pending + Math.max(time - last, 0), step * 4);
                last = time;
                while (pending >= step) {
                    app.frame();
                    pending -= step;
                }
                app.draw();
                requestAnimationFrame(loop);
            };
            requestAnimationFrame(loop);
        } catch (error) {
            play.textContent = `The demo failed to load: ${error.message}`;
        }
    </script>

.. raw:: html

    <details class="demo-source"><summary>Source of the demo</summary>

.. literalinclude:: ../examples/hello.py

.. raw:: html

    </details>

Setup
=====

Load pgweb before ``import pygame``, it needs the canvas for input.

.. code:: js

    const pyodide = await loadPyodide()
    await pyodide.loadPackage('micropip')
    await pyodide.pyimport('micropip').install('pgweb==0.9.2')

    const pgweb = pyodide.pyimport('pgweb')
    eval(pgweb._extern_js)(pyodide, canvas)

Frame loop
==========

The browser owns the frame loop, a ``while True:`` loop freezes the page.
Put one frame in a function and call it from ``requestAnimationFrame``, as the demo does.

.. code:: py

    def frame():
        for event in pygame.event.get():
            ...
        dt = clock.tick() / 1000.0
        ...

.. code:: js

    const frame = pyodide.globals.get('frame')
    const loop = () => {
        frame()
        requestAnimationFrame(loop)
    }
    requestAnimationFrame(loop)

- ``clock.tick()`` without a framerate works, ``clock.tick(60)`` raises because waiting would block the browser.
- ``set_mode`` ignores ``OPENGL`` and ``vsync``, ``gl_set_attribute`` does nothing, so desktop OpenGL code runs unchanged. The OpenGL context comes from the canvas.

Input
=====

Keyboard, text, mouse buttons, motion and the wheel come from the canvas as regular pygame events.
Mouse positions follow the ``set_mode`` size, whatever size the canvas is shown at.
Touch drives the mouse with the first finger, the canvas does not scroll or zoom the page.

``pygame.mouse.set_relative_mode(True)`` locks the pointer on the next click, the locking click is not sent to the game.
While locked, ``MOUSEMOTION`` events carry ``rel`` and ``pygame.mouse.get_rel()`` works as on desktop.
Esc releases the lock in every browser, the next click locks again. ``set_relative_mode(False)`` releases it.

Audio
=====

``pygame.mixer`` plays through WebAudio. Browsers keep audio muted until the first key press or click.

Building
========

.. code:: sh

    git submodule update --init
    podman build . -o dist

``dist/`` gets the sdist and the wasm wheel, the same container runs in the GitHub build action.
The docs install the released pgweb with micropip and build with:

.. code:: sh

    podman build . -f docs/Containerfile -t pgweb-docs && podman run --rm -p 8000:80 pgweb-docs

License
=======

- pgweb: LGPL-2.1
- pygame-ce: LGPL-2.1
- SDL, SDL_image, SDL_ttf: zlib
- FreeType: FTL

The license texts are installed with the wheel in ``pgweb/licenses``.
