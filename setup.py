import glob
import os
import sysconfig
import tomllib

from setuptools import Extension, setup
from setuptools.command.build_py import build_py

wasm = os.getenv('PYODIDE') or str(sysconfig.get_config_var('HOST_GNU_TYPE')).startswith('wasm')

PGCE = 'vendor/pygame-ce'
SDL = 'vendor/SDL'
SDL_IMAGE = 'vendor/SDL_image'
SDL_TTF = 'vendor/SDL_ttf'
FREETYPE = 'vendor/freetype'

DROPPED_MODULES = {'_camera_opencv', 'camera', 'macosx', 'midi', 'sndarray', '_debug', 'ftfont', 'window', '_audio', '_sdl3_mixer'}

SDL_DIRS = [
    '', 'atomic', 'audio', 'audio/dummy', 'cpuinfo', 'dynapi', 'events', 'file',
    'filesystem/dummy', 'haptic', 'haptic/dummy', 'hidapi', 'joystick', 'joystick/dummy',
    'libm', 'loadso/dummy', 'locale', 'locale/dummy', 'misc', 'misc/dummy', 'power',
    'render', 'render/*', 'sensor', 'sensor/dummy', 'stdlib', 'thread', 'thread/generic',
    'timer', 'timer/unix', 'video', 'video/dummy', 'video/yuv2rgb',
]

SDL_IMAGE_SOURCES = [
    'IMG.c', 'IMG_avif.c', 'IMG_bmp.c', 'IMG_gif.c', 'IMG_jpg.c', 'IMG_jxl.c', 'IMG_lbm.c',
    'IMG_pcx.c', 'IMG_png.c', 'IMG_pnm.c', 'IMG_qoi.c', 'IMG_stb.c', 'IMG_svg.c', 'IMG_tga.c',
    'IMG_tif.c', 'IMG_webp.c', 'IMG_xcf.c', 'IMG_xpm.c', 'IMG_xv.c', 'IMG_xxx.c',
]

FREETYPE_SOURCES = [
    'base/ftsystem.c', 'base/ftinit.c', 'base/ftdebug.c', 'base/ftbase.c', 'base/ftbbox.c',
    'base/ftglyph.c', 'base/ftbdf.c', 'base/ftbitmap.c', 'base/ftcid.c', 'base/ftfstype.c',
    'base/ftgasp.c', 'base/ftgxval.c', 'base/ftmm.c', 'base/ftotval.c', 'base/ftpatent.c',
    'base/ftpfr.c', 'base/ftstroke.c', 'base/ftsynth.c', 'base/fttype1.c', 'base/ftwinfnt.c',
    'bdf/bdf.c', 'cff/cff.c', 'cid/type1cid.c', 'pcf/pcf.c', 'pfr/pfr.c', 'sfnt/sfnt.c',
    'truetype/truetype.c', 'type1/type1.c', 'type42/type42.c', 'winfonts/winfnt.c',
    'smooth/smooth.c', 'raster/raster.c', 'sdf/sdf.c', 'svg/svg.c', 'autofit/autofit.c',
    'cache/ftcache.c', 'gzip/ftgzip.c', 'lzw/ftlzw.c', 'psaux/psaux.c', 'pshinter/pshinter.c',
    'psnames/psnames.c',
]

BASE_C_PATCHES = [
    ('    load_submodule("pygame", PyInit_pg_mixer(), "mixer");\n', ''),
    ('    load_submodule("pygame.mixer", PyInit_mixer_music(), "music");\n', ''),
    ('#include "mixer.c"\n', ''),
    ('#include "display.c"\n', '#include "display_web.c"\n'),
    ('#include "time.c"\n', '#include "time_web.c"\n'),
    ('#include "music.c"\n', ''),
    (
        '#include "mouse.c"\n',
        'void\nwi_init_mouse(void);\n'
        '#define SDL_SetRelativeMouseMode(enabled) (wi_init_mouse(), SDL_SetRelativeMouseMode(enabled))\n'
        '#include "mouse.c"\n'
        '#undef SDL_SetRelativeMouseMode\n',
    ),
    (
        '#include "event.c"\n',
        'static void\nwi_pump_events(void);\n'
        '#define SDL_PumpEvents() (SDL_PumpEvents(), wi_pump_events())\n'
        '#include "event.c"\n'
        '#undef SDL_PumpEvents\n',
    ),
    ('    TTF_Init();\n', '    SDL_SetHint(SDL_HINT_VIDEODRIVER, "dummy");\n    TTF_Init();\n'),
    ('PyMODINIT_FUNC\nPyInit__render(void);\n', 'PyMODINIT_FUNC\nPyInit__render(void);\nPyMODINIT_FUNC\nPyInit_webinput(void);\n'),
    (
        '    load_submodule("pygame", PyInit__freetype(), "_freetype");\n',
        '    {\n'
        '        extern struct PyModuleDef _freetypemodule;\n'
        '        PyObject *ftm = PyInit__freetype();\n'
        '        PyState_AddModule(ftm, &_freetypemodule);\n'
        '        load_submodule("pygame", ftm, "_freetype");\n'
        '    }\n',
    ),
    (
        '    load_submodule("pygame", PyInit_system(), "system");\n',
        '    load_submodule("pygame", PyInit_system(), "system");\n'
        '    load_submodule("pygame", PyInit_webinput(), "webinput");\n',
    ),
]


DISPLAY_C_PATCHES = [
    ('    if (flag == -1) { /*an undefined/unsupported val, ignore*/\n', '    if (1) {\n'),
    (
        '                                     &flags, &depth, &display, &vsync)) {\n        return NULL;\n    }\n',
        '                                     &flags, &depth, &display, &vsync)) {\n        return NULL;\n    }\n'
        '    flags &= ~PGS_OPENGL;\n'
        '    vsync = 0;\n',
    ),
]

TIME_C_PATCHES = [
    (
        '    if (!PyArg_ParseTuple(arg, "|f", &framerate)) {\n        return NULL;\n    }\n',
        '    if (!PyArg_ParseTuple(arg, "|f", &framerate)) {\n        return NULL;\n    }\n'
        '    if (framerate) {\n'
        '        return RAISE(PyExc_RuntimeError, "Clock.tick(framerate) would block the browser, '
        'call tick() without a framerate and let requestAnimationFrame pace the frames, '
        'see https://github.com/szabolcsdombi/pgweb#porting");\n'
        '    }\n',
    ),
]


def write_patched(name, patches):
    source = open(f'{PGCE}/src_c/{name}.c').read()
    for old, new in patches:
        assert source.count(old) == 1, f'upstream {name}.c changed: {old!r}'
        source = source.replace(old, new)
    open(f'src/{name}_web.c', 'w').write(source)


def write_base_c():
    source = open(f'{PGCE}/src_c/base.c').read()
    for old, new in BASE_C_PATCHES:
        assert source.count(old) == 1, f'upstream base.c changed: {old!r}'
        source = source.replace(old, new)
    open('src/base_web.c', 'w').write(source + '\n#include "webinput.c"\n')


def pygame_version_macros():
    version = tomllib.load(open(f'{PGCE}/pyproject.toml', 'rb'))['project']['version'].split('.')
    tag = f'".{version[3]}"' if len(version) == 4 else '""'
    return [('PG_MAJOR_VERSION', version[0]), ('PG_MINOR_VERSION', version[1]), ('PG_PATCH_VERSION', version[2]), ('PG_VERSION_TAG', tag)]


class BuildPy(build_py):
    def find_package_modules(self, package, package_dir):
        return [m for m in super().find_package_modules(package, package_dir) if m[1] not in DROPPED_MODULES]


ext_modules = []
packages = ['pgweb']
package_dir = {'pgweb': 'src/pgweb'}
package_data = {'pgweb': ['pgweb.js', 'licenses/*.txt']}

if wasm:
    write_base_c()
    write_patched('display', DISPLAY_C_PATCHES)
    write_patched('time', TIME_C_PATCHES)
    sources = ['src/base_web.c', 'src/webmouse.c', f'{PGCE}/src_c/bitmask.c', f'{PGCE}/src_c/rotozoom.c', f'{PGCE}/src_c/SDL_gfx/SDL_gfxPrimitives.c']
    sources += [f for d in SDL_DIRS for f in sorted(glob.glob(f'{SDL}/src/{d}/*.c'))]
    sources += [f'{SDL_IMAGE}/src/{f}' for f in SDL_IMAGE_SOURCES]
    sources += [f'{SDL_TTF}/SDL_ttf.c']
    sources += [f'{FREETYPE}/src/{f}' for f in FREETYPE_SOURCES]
    wasm_flags = ['-fwasm-exceptions', '-sSUPPORT_LONGJMP=wasm']
    ext_modules = [
        Extension(
            name='pygame.base',
            sources=sources,
            include_dirs=['src', f'{PGCE}/src_c', f'{SDL}/include', f'{SDL_IMAGE}/include', SDL_TTF, f'{FREETYPE}/include'],
            define_macros=pygame_version_macros() + [
                ('BUILD_STATIC', '1'),
                ('NO_SDL2', '1'),
                ('USE_STBIMAGE', None),
                ('LOAD_BMP', None),
                ('LOAD_GIF', None),
                ('LOAD_JPG', None),
                ('LOAD_PNG', None),
                ('LOAD_QOI', None),
                ('LOAD_TGA', None),
                ('TTF_USE_HARFBUZZ', '0'),
                ('FT2_BUILD_LIBRARY', None),
            ],
            extra_compile_args=['-include', 'src/sdl_config_web.h'] + wasm_flags,
            extra_link_args=wasm_flags,
        ),
    ]
    packages += ['pygame', 'pygame._sdl2', 'pygame.mixer']
    package_dir |= {'pygame': f'{PGCE}/src_py', 'pygame._sdl2': f'{PGCE}/src_py/_sdl2', 'pygame.mixer': 'src/mixer'}
    package_data |= {'pygame': ['freesansbold.ttf']}

setup(
    name='pgweb',
    version='0.9.2',
    description='pygame-ce surfaces, draw, transform, image, font, input and mixer for pyodide',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    license='LGPL-2.1',
    python_requires='>=3.13',
    packages=packages,
    package_dir=package_dir,
    package_data=package_data,
    ext_modules=ext_modules,
    cmdclass={'build_py': BuildPy},
)
