
import pygame
import sys

from libs_constantas.col import col

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Untitled Game")

clock = pygame.time.Clock()
running = True
paused = False
delta_time = 0

scene = None
pause_font = pygame.font.SysFont("consolas", 36, bold=True)

while running:
    delta_time = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                paused = not paused

        if scene is not None and not paused:
            scene.handle_event(event)

    if scene is not None and not paused:
        scene.update(delta_time)

    screen.fill(col["bg"])

    if scene is not None:
        scene.draw(screen)

    if paused:
        blackout = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        blackout.fill((0, 0, 0, 160))
        screen.blit(blackout, (0, 0))
        pause_text = pause_font.render("PAUSED", True, (255, 255, 255))
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(pause_text, pause_rect)
    pygame.display.flip()

pygame.quit()
sys.exit()
