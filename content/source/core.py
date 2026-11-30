
import pygame
import sys

from libs_constantas.col import col


class Game:
    def __init__(self):
        pygame.init()

        self.SCREEN_WIDTH = 800
        self.SCREEN_HEIGHT = 600
        self.FPS = 60

        self.screen = pygame.display.set_mode(
            (self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
        )

        pygame.display.set_caption("Untitled Game")

        self.clock = pygame.time.Clock()
        self.delta_time = 0

        self.running = True
        self.paused = False

        self.scene = None

    def change_scene(self, scene):
        if self.scene is not None:
            if hasattr(self.scene, "on_exit"):
                self.scene.on_exit()

        self.scene = scene

        if hasattr(self.scene, "on_enter"):
            self.scene.on_enter()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.paused = not self.paused

            if self.scene and not self.paused:
                self.scene.handle_event(event)

    def update(self):
        if self.scene and not self.paused:
            self.scene.update(self.delta_time)

    def draw(self):
        self.screen.fill(col["bg"])

        if self.scene:
            self.scene.draw(self.screen)

        if self.paused:
            self.draw_pause()

        pygame.display.flip()

    def draw_pause(self):
        overlay = pygame.Surface(
            (self.SCREEN_WIDTH, self.SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        font = pygame.font.SysFont("consolas", 36, bold=True)
        text = font.render("PAUSED", True, (255, 255, 255))

        rect = text.get_rect(
            center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2)
        )

        self.screen.blit(text, rect)

    def run(self):
        while self.running:
            self.delta_time = self.clock.tick(self.FPS) / 1000

            self.handle_events()
            self.update()
            self.draw()

        self.quit()

    def quit(self):
        self.running = False
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
