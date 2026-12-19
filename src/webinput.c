#define WI_CAP 256

enum { WI_KEYDOWN = 1, WI_KEYUP, WI_TEXT, WI_MOTION, WI_BUTTONDOWN, WI_BUTTONUP, WI_WHEEL, WI_RELMOTION };

static int32_t wi_buf[1 + WI_CAP * 3];

extern int wi_relative_mode;

extern void SDL_SetKeyboardFocus(SDL_Window *window);
extern void SDL_SetMouseFocus(SDL_Window *window);
extern int SDL_SendKeyboardKey(Uint8 state, SDL_Scancode scancode);
extern int SDL_SendKeyboardText(const char *text);
extern int SDL_SendMouseMotion(SDL_Window *window, Uint32 mouseID, int relative, int x, int y);
extern int SDL_SendMouseButton(SDL_Window *window, Uint32 mouseID, Uint8 state, Uint8 button);
extern int SDL_SendMouseWheel(SDL_Window *window, Uint32 mouseID, float x, float y, SDL_MouseWheelDirection direction);

static void
wi_text(Uint32 c)
{
    char s[5] = {0};
    if (c < 0x80) {
        s[0] = c;
    }
    else if (c < 0x800) {
        s[0] = 0xC0 | c >> 6;
        s[1] = 0x80 | (c & 0x3F);
    }
    else if (c < 0x10000) {
        s[0] = 0xE0 | c >> 12;
        s[1] = 0x80 | (c >> 6 & 0x3F);
        s[2] = 0x80 | (c & 0x3F);
    }
    else {
        s[0] = 0xF0 | c >> 18;
        s[1] = 0x80 | (c >> 12 & 0x3F);
        s[2] = 0x80 | (c >> 6 & 0x3F);
        s[3] = 0x80 | (c & 0x3F);
    }
    SDL_SendKeyboardText(s);
}

static PyObject *
wi_buffer(PyObject *self, PyObject *_null)
{
    return PyMemoryView_FromMemory((char *)wi_buf, sizeof(wi_buf), PyBUF_WRITE);
}

static PyObject *
wi_state(PyObject *self, PyObject *_null)
{
    return PyMemoryView_FromMemory((char *)&wi_relative_mode, sizeof(wi_relative_mode), PyBUF_READ);
}

static void
wi_pump_events(void)
{
    SDL_Window *win = pg_GetDefaultWindow();
    int width = 0;
    int height = 0;
    SDL_GetWindowSize(win, &width, &height);
    if (SDL_GetKeyboardFocus() != win) {
        SDL_SetKeyboardFocus(win);
    }
    if (SDL_GetMouseFocus() != win) {
        SDL_SetMouseFocus(win);
    }
    for (int i = 0; i < wi_buf[0]; i++) {
        int32_t *r = wi_buf + 1 + i * 3;
        switch (r[0]) {
            case WI_KEYDOWN:
                SDL_SendKeyboardKey(SDL_PRESSED, r[1]);
                break;
            case WI_KEYUP:
                SDL_SendKeyboardKey(SDL_RELEASED, r[1]);
                break;
            case WI_TEXT:
                wi_text(r[1]);
                break;
            case WI_MOTION:
                SDL_SendMouseMotion(win, 0, 0, ((int64_t)r[1] * width) >> 16, ((int64_t)r[2] * height) >> 16);
                break;
            case WI_RELMOTION:
                SDL_SendMouseMotion(win, 0, 1, r[1], r[2]);
                break;
            case WI_BUTTONDOWN:
                SDL_SendMouseButton(win, 0, SDL_PRESSED, r[1]);
                break;
            case WI_BUTTONUP:
                SDL_SendMouseButton(win, 0, SDL_RELEASED, r[1]);
                break;
            case WI_WHEEL:
                SDL_SendMouseWheel(win, 0, r[1], r[2], SDL_MOUSEWHEEL_NORMAL);
                break;
        }
    }
    wi_buf[0] = 0;
}

static PyMethodDef wi_methods[] = {
    {"buffer", wi_buffer, METH_NOARGS, NULL},
    {"state", wi_state, METH_NOARGS, NULL},
    {NULL, NULL, 0, NULL}};

PyMODINIT_FUNC
PyInit_webinput(void)
{
    static struct PyModuleDef def = {PyModuleDef_HEAD_INIT, "webinput", NULL,
                                     -1, wi_methods};
    PyObject *m = PyModule_Create(&def);
    PyModule_AddIntConstant(m, "CAP", WI_CAP);
    return m;
}
