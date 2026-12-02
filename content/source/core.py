
import pygame
import sys

from systems.scene_manager import SceneManager
from systems.dialogue_manager import DialogueManager
from systems.interaction_manager import InteractionManager
from ui.m_menu import Interface
from libs_constantas.col import col

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Untitled Game")

clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 24)

scene_manager = SceneManager("content/data/scenes")
dialogue_manager = DialogueManager("content/data/dialogs.json")
interaction_manager = InteractionManager(dialogue_manager)
interface = Interface()

scene = scene_manager.load("room")

running = True

while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if dialogue_manager.get_current():
                node = dialogue_manager.get_current()
                choices = node.get("choices", [])

                if choices:
                    for i, choice in enumerate(choices):
                        button_rect = pygame.Rect(
                            45, SCREEN_HEIGHT - 110 + i * 25,
                            700, 25
                        )

                        if button_rect.collidepoint(event.pos):
                            dialogue_manager.choose(i)
                            break
                else:
                    dialogue_manager.choose(0)
            else:
                interaction_manager.click(scene, event.pos)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if dialogue_manager.get_current():
                    dialogue_manager.close()
                else:
                    running = False

    if not dialogue_manager.get_current():
        scene.update(dt)
        interaction_manager.update(scene)

    screen.fill(col["bg"])

    scene.draw(screen)

    player_label = font.render(
        "PLAYER", True, (255, 255, 255)
    )
    screen.blit(player_label, scene.player.rect)

    interface.draw_dialogue(screen, dialogue_manager)

    pygame.display.flip()

pygame.quit()
sys.exit()
