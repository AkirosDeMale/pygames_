
import pygame
import sys

from systems.scene_manager import SceneManager
from systems.dialogue_manager import DialogueManager
from systems.interaction_manager import InteractionManager
from ui.m_menu import Interface
from ui.s_menu import SettingsMenu
from ui.cursor import GameCursor

from libs_constantas.col import col

pygame.init()
pygame.joystick.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

pygame.display.set_caption("Untitled Game")
pygame.mixer.init()

click_sound = pygame.mixer.Sound("content/sound/ui/ui_click.wav")
click_sound.set_volume(0.5)

clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 24)

joysticks = []

for i in range(pygame.joystick.get_count()):
    joystick = pygame.joystick.Joystick(i)
    joystick.init()

    joysticks.append(joystick)

    print("Controller:", joystick.get_name())



scene_manager = SceneManager("content/data/scenes")
dialogue_manager = DialogueManager("content/data/dialogs.json")
interaction_manager = InteractionManager(dialogue_manager)

interface = Interface()
settings_menu = SettingsMenu()

screen = settings_menu.apply_display()
scene = scene_manager.load("room")
# GEAY
cursor = GameCursor(screen.get_size())
pygame.mouse.set_visible(False)
def click_at_cursor():
    if settings_menu.opened:
        down = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": cursor.pos, "button": 1}
        )
        up = pygame.event.Event(
            pygame.MOUSEBUTTONUP,
            {"pos": cursor.pos, "button": 1}
        )

        settings_menu.handle_event(down)
        settings_menu.handle_event(up)

    elif dialogue_manager.get_current():
        interface.handle_click(cursor.pos, dialogue_manager)

    else:
        interaction_manager.click(scene, cursor.pos)

running = True

while running:

    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False
            continue

        # Мышь
        if event.type == pygame.MOUSEMOTION:
            cursor.update_mouse(event.pos)

        if event.type == pygame.MOUSEBUTTONDOWN:
            cursor.update_mouse(event.pos)

            if event.button == 1:
                if settings_menu.opened:
                    settings_menu.handle_event(event)
                else:
                    click_at_cursor()

            continue

        # Настройки
        if settings_menu.opened:
            new_screen = settings_menu.handle_event(event)

            if new_screen is not None:
                screen = new_screen
                cursor.set_screen_size(screen.get_size())

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                settings_menu.opened = False

            continue

        # Клавиатура
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_F1:
                settings_menu.opened = True

            elif dialogue_manager.get_current():
                if event.key == pygame.K_ESCAPE:
                    dialogue_manager.close()
                else:
                    interface.handle_key(event.key, dialogue_manager)

            elif event.key == pygame.K_ESCAPE:
                running = False

        # Геймпад
        if event.type == pygame.JOYBUTTONDOWN:
            cursor.press()
            click_sound.play()
            # A — клик
            if event.button == 0:
                click_at_cursor()

            # B — закрыть диалог
            elif event.button == 1:
                if dialogue_manager.get_current():
                    dialogue_manager.close()
                elif settings_menu.opened:
                    settings_menu.opened = False

            # Start — настройки
            elif event.button == 7:
                settings_menu.opened = not settings_menu.opened

        # Подключение / отключение контроллера
        if event.type == pygame.JOYDEVICEADDED:
            joystick = pygame.joystick.Joystick(event.device_index)
            joystick.init()
            joysticks.append(joystick)

        elif event.type == pygame.JOYDEVICEREMOVED:
            joysticks = [
                joy for joy in joysticks
                if joy.get_instance_id() != event.instance_id
            ]
    
    if not running:
        break
    if not settings_menu.opened:
        if not dialogue_manager.get_current():
            scene.update(dt)
            interaction_manager.update(scene)
    scene.draw(screen)
    interface.draw_dialogue(screen, dialogue_manager)
    settings_menu.draw(screen)
    
    active_joystick = joysticks[0] if joysticks else None
    cursor.update_controller(active_joystick, dt)
    cursor.draw(screen)
    pygame.display.flip()
pygame.quit()
sys.exit()
