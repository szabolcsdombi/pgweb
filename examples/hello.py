import moderngl
import pygame

RENDER_SIZE = (640, 360)
WINDOW_SIZE = (1920, 1080)

SCREEN_VERT = '''
    #version 330 core

    vec2 vertices[3] = vec2[](
        vec2(-1.0, -1.0),
        vec2(3.0, -1.0),
        vec2(-1.0, 3.0)
    );

    out vec2 v_uv;

    void main() {
        gl_Position = vec4(vertices[gl_VertexID], 0.0, 1.0);
        v_uv = vertices[gl_VertexID] * 0.5 + 0.5;
    }
'''

SCREEN_FRAG = '''
    #version 330 core

    uniform sampler2D Texture;

    in vec2 v_uv;

    layout (location = 0) out vec4 out_color;

    void main() {
        vec2 uv = vec2(v_uv.x, 1.0 - v_uv.y);
        out_color = vec4(texture(Texture, uv).rgb, 1.0);
    }
'''


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_mode(RENDER_SIZE)

        self.screen = pygame.Surface(RENDER_SIZE)
        self.font = pygame.font.Font(None, 28)
        self.player = pygame.Rect(300, 160, 40, 40)
        self.clicks = 0

        self.ctx = moderngl.get_context()
        self.ctx.screen.size = WINDOW_SIZE
        self.texture = self.ctx.texture(RENDER_SIZE, 'rgba8unorm')
        self.ctx.shaders['screen.vert'] = SCREEN_VERT
        self.ctx.shaders['screen.frag'] = SCREEN_FRAG
        self.pipeline = self.ctx.pipeline(
            'screen.vert',
            'screen.frag',
            samplers={'Texture': 0},
            vertex_array=self.ctx.empty_vertex_array,
            vertices=3,
            framebuffer=self.ctx.screen,
            resources=self.ctx.resources(
                samplers={
                    0: self.ctx.sampler(
                        self.texture,
                        wrap_x='clamp_to_edge',
                        wrap_y='clamp_to_edge',
                        min_filter='nearest',
                        mag_filter='nearest',
                    ),
                },
            ),
        )

    def frame(self):
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.clicks += 1

        keys = pygame.key.get_pressed()
        self.player.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 4
        self.player.y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 4

        self.screen.fill((20, 24, 32))
        pygame.draw.rect(self.screen, (240, 180, 40), self.player)
        pygame.draw.circle(self.screen, (80, 200, 255), pygame.mouse.get_pos(), 12, 3)
        text = self.font.render(f'arrows move, clicks: {self.clicks}', True, 'white')
        self.screen.blit(text, (12, 12))

    def draw(self):
        self.texture.write(pygame.image.tobytes(self.screen, 'RGBA'))
        self.ctx.start_frame()
        self.pipeline.run()
        self.ctx.end_frame()


app = App()
