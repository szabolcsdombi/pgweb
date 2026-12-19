#include "../vendor/SDL/src/events/SDL_mouse_c.h"

int wi_relative_mode;

static int
wi_set_relative_mode(SDL_bool enabled)
{
    wi_relative_mode = enabled;
    return 0;
}

void
wi_init_mouse(void)
{
    SDL_GetMouse()->SetRelativeMouseMode = wi_set_relative_mode;
}
