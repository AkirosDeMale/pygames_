
import pygame
import sys

from systems.scene_manager import SceneManager
from systems.dialogue_manager import DialogueManager
from systems.interaction_manager import InteractionManager
from ui.m_menu import Interface
from libs_constantas.col import col

pygame.init()

# рофла ради йоу
pygame.joystick.init()

joysticks = []

for i in range(pygame.joystick.get_count()):
    joystick = pygame.joystick.Joystick(i)
    joystick.init()
    joysticks.append(joystick)
    print("Controller:", joystick.get_name())

# люто читал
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
                interface.handle_click(
                    event.pos,
                    dialogue_manager
                )
            else:
                interaction_manager.click(scene, event.pos)

        elif event.type == pygame.KEYDOWN:
            if dialogue_manager.get_current():

                if event.key == pygame.K_ESCAPE:
                    dialogue_manager.close()

                else:
                    interface.handle_key(
                        event.key,
                        dialogue_manager
                    )

            elif event.key == pygame.K_ESCAPE:
                running = False

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:  # A
                print("A pressed")

            elif event.button == 1:  # B
                print("B pressed")

            elif event.button == 7:  # Start
                print("Start pressed")

    if not dialogue_manager.get_current():
        scene.update(dt)
        interaction_manager.update(scene)

    #background = pygame.image.load(str(scene.background))#pygame.image.load("content/material/bg/bg_01.png")
    #print(background.get_size())
    #background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
    #screen.blit(background, (0, 0))

    scene.draw(screen)

    interface.draw_dialogue(screen, dialogue_manager)

    pygame.display.flip()

pygame.quit()
sys.exit()
