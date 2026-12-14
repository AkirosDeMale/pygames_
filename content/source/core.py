
import pygame
import sys

from systems.scene_manager import SceneManager
from systems.dialogue_manager import DialogueManager
from systems.interaction_manager import InteractionManager
from systems.game_state import game_state
from systems.save_manager import SaveManager
from ui.rm_menu import MainMenu
from ui.m_menu import Interface
from ui.s_menu import SettingsMenu
from ui.cursor import GameCursor

pygame.init()
pygame.joystick.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

pygame.display.set_caption("Untitled Game")

if not pygame.mixer.get_init():
    pygame.mixer.init()

click_sound = pygame.mixer.Sound("content/sound/ui/ui_click.wav")
click_sound.set_volume(0.5)

clock = pygame.time.Clock()

joysticks = []

for i in range(pygame.joystick.get_count()):
    joystick = pygame.joystick.Joystick(i)
    joystick.init()
    joysticks.append(joystick)
    print("Controller:", joystick.get_name())

scene_manager = SceneManager("content/data/scenes")
dialogue_manager = DialogueManager("content/data/dialogs.json")
interaction_manager = InteractionManager(dialogue_manager, scene_manager)

interface = Interface()
settings_menu = SettingsMenu()

save_manager = SaveManager()
main_menu = MainMenu(save_manager, settings_menu)

screen = settings_menu.apply_display()
scene = None

cursor = GameCursor(screen.get_size())
PIXEL_SCALE = 3

render_surface = pygame.Surface(
    (
        screen.get_width() // PIXEL_SCALE,
        screen.get_height() // PIXEL_SCALE
    )
)

pixel_overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

for x in range(0, screen.get_width(), 3):
    pygame.draw.line(
        pixel_overlay,
        (0, 0, 0, 20),
        (x, 0),
        (x, screen.get_height())
    )

for y in range(0, screen.get_height(), 3):
    pygame.draw.line(
        pixel_overlay,
        (0, 0, 0, 20),
        (0, y),
        (screen.get_width(), y)
    )


def start_new_game():
    global scene

    game_state.inventory.clear()
    game_state.flags.clear()

    scene = scene_manager.load("room")

    main_menu.opened = False
    main_menu.page = "main"
    settings_menu.opened = False

    pygame.mouse.set_visible(False)


def load_game(filename):
    global scene

    data = save_manager.load_save(filename)

    if not data:
        print("Не удалось загрузить сохранение.")
        return

    game_state.inventory = set(data.get("inventory", []))
    game_state.flags = set(data.get("flags", []))

    scene = scene_manager.load(data["scene"])

    player_data = data.get("player", {})

    scene.player.x = float(player_data.get("x", scene.player.x))
    scene.player.y = float(player_data.get("y", scene.player.y))

    scene.player.rect.topleft = (
        round(scene.player.x),
        round(scene.player.y)
    )

    scene.player.target = None

    main_menu.opened = False
    main_menu.page = "main"
    settings_menu.opened = False

    pygame.mouse.set_visible(False)


def handle_main_menu_action(action):
    global running

    if action is None:
        return

    if action == "new_game":
        start_new_game()

    elif action == "continue":
        saves = save_manager.get_saves()

        if saves:
            load_game(saves[0]["filename"])
        else:
            start_new_game()

    elif action == "load_menu":
        main_menu.page = "saves"
        main_menu.selected_index = 0
        main_menu.scroll = 0

    elif isinstance(action, tuple) and action[0] == "load":
        load_game(action[1])

    elif action == "settings":
        main_menu.open_settings()

    elif isinstance(action, tuple) and action[0] == "display":
        apply_new_screen(action[1])

    elif action == "quit":
        running = False


def click_at_cursor():
    if settings_menu.opened:
        down = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "pos": cursor.pos,
                "button": 1
            }
        )
        settings_menu.handle_event(down)

    elif dialogue_manager.get_current():
        interface.handle_click(cursor.pos, dialogue_manager)

    elif scene is not None:
        interaction_manager.click(scene, cursor.pos)


def apply_new_screen(new_screen):
    global screen
    global render_surface
    global pixel_overlay

    if new_screen is not None:
        screen = new_screen

        cursor.set_screen_size(screen.get_size())

        render_surface = pygame.Surface(
            (
                screen.get_width() // PIXEL_SCALE,
                screen.get_height() // PIXEL_SCALE
            )
        )

        pixel_overlay = pygame.Surface(
            screen.get_size(),
            pygame.SRCALPHA
        )

        for x in range(0, screen.get_width(), 3):
            pygame.draw.line(
                pixel_overlay,
                (0, 0, 0, 20),
                (x, 0),
                (x, screen.get_height())
            )

        for y in range(0, screen.get_height(), 3):
            pygame.draw.line(
                pixel_overlay,
                (0, 0, 0, 20),
                (0, y),
                (screen.get_width(), y)
            )


running = True

while running:
    dt = clock.tick(FPS) / 1000
    active_joystick = joysticks[0] if joysticks else None

    if scene is not None and not main_menu.opened and not settings_menu.opened:
        interaction_manager.update(scene)

    if scene_manager.current_scene is not scene:
        scene = scene_manager.current_scene

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            continue

        if event.type == pygame.MOUSEMOTION:
            cursor.update_mouse(event.pos)
            interface.using_controller = False
            settings_menu.using_controller = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            cursor.update_mouse(event.pos)
            interface.using_controller = False
            settings_menu.using_controller = False

            if main_menu.opened:
                action = main_menu.handle_event(event)
                handle_main_menu_action(action)

            elif settings_menu.opened:
                apply_new_screen(settings_menu.handle_event(event))

            elif event.button == 1:
                if dialogue_manager.get_current():
                    interface.handle_click(event.pos, dialogue_manager)

                elif scene is not None:
                    interaction_manager.click(scene, event.pos)

            continue

        if event.type == pygame.MOUSEBUTTONUP:
            if main_menu.opened:
                main_menu.handle_event(event)

            elif settings_menu.opened:
                settings_menu.handle_event(event)

        if event.type == pygame.MOUSEWHEEL:
            if main_menu.opened:
                main_menu.handle_event(event)

        if event.type == pygame.KEYDOWN:

            if main_menu.opened:
                action = main_menu.handle_event(event)
                handle_main_menu_action(action)
                continue

            if settings_menu.opened:
                if event.key in (pygame.K_ESCAPE, pygame.K_F1):
                    settings_menu.opened = False

                    if scene is None:
                        main_menu.opened = True
                        main_menu.page = "main"

                continue

            if event.key == pygame.K_ESCAPE and not dialogue_manager.get_current():
                main_menu.opened = True
                main_menu.page = "main"
                main_menu.selected_index = 0
                pygame.mouse.set_visible(True)
                continue

            if event.key == pygame.K_F5 and scene is not None:
                filename = save_manager.create_save(
                    scene,
                    game_state
                )
                print(f"Игра сохранена: {filename}")
                continue

            if event.key == pygame.K_F1:
                settings_menu.opened = not settings_menu.opened
                continue

            if dialogue_manager.get_current():
                if event.key == pygame.K_ESCAPE:
                    dialogue_manager.close()
                else:
                    interface.handle_key(event.key, dialogue_manager)

        if event.type == pygame.JOYBUTTONDOWN:
            click_sound.set_volume(
                settings_menu.settings["sfx_volume"] * 0.5
            )
            click_sound.play()
            cursor.press()

            if main_menu.opened:
                if event.button == 0:
                    action = main_menu.handle_controller_confirm()
                    handle_main_menu_action(action)

                elif event.button in (1, 7):
                    if main_menu.page == "settings":
                        main_menu.close_settings()

                    elif main_menu.page == "saves":
                        main_menu.page = "main"
                        main_menu.selected_index = 0

                continue

            if settings_menu.opened:
                if event.button == 0:
                    apply_new_screen(
                        settings_menu.handle_controller_confirm()
                    )

                elif event.button in (1, 7):
                    settings_menu.opened = False

                continue

            if dialogue_manager.get_current():
                if event.button == 0:
                    interface.handle_controller_confirm(dialogue_manager)

                elif event.button == 1:
                    dialogue_manager.close()

                elif event.button == 7:
                    settings_menu.opened = True

                continue

            if event.button == 0:
                click_at_cursor()

            elif event.button == 1:
                pass

            elif event.button == 11:
                print("Start нажата")
                main_menu.opened = True
                main_menu.page = "main"
                main_menu.selected_index = 0
                pygame.mouse.set_visible(True)
                    

        if event.type == pygame.JOYDEVICEADDED:
            joystick = pygame.joystick.Joystick(event.device_index)
            joystick.init()
            joysticks.append(joystick)
            print("Controller:", joystick.get_name())

        elif event.type == pygame.JOYDEVICEREMOVED:
            joysticks = [
                joy for joy in joysticks
                if joy.get_instance_id() != event.instance_id
            ]

    if not running:
        break

    active_joystick = joysticks[0] if joysticks else None

    if main_menu.opened:
        main_menu.update_controller(active_joystick, dt)

    elif settings_menu.opened:
        settings_menu.update_controller(active_joystick, dt)

    elif dialogue_manager.get_current():
        interface.update_controller(
            active_joystick,
            dt,
            dialogue_manager
        )

    elif active_joystick:
        cursor.update_controller(active_joystick, dt)

    click_sound.set_volume(
        settings_menu.settings["sfx_volume"] * 0.5
    )

    if (
        not main_menu.opened
        and not settings_menu.opened
        and not dialogue_manager.get_current()
        and scene is not None
    ):
        scene.update(dt)
        interaction_manager.update(scene)

    if main_menu.opened:
        main_menu.draw(screen)

    else:
        if scene is not None:
            scene.draw(screen)

        interface.draw_dialogue(screen, dialogue_manager)

        if settings_menu.opened:
            settings_menu.draw(screen)

    if main_menu.opened:
        pygame.mouse.set_visible(True)

    elif settings_menu.opened:
        pygame.mouse.set_visible(True)

    else:
        pygame.mouse.set_visible(False)

        if not dialogue_manager.get_current() or not interface.using_controller:
            cursor.draw(screen)

    screen.blit(pixel_overlay, (0, 0))
    pygame.display.flip()


pygame.quit()
sys.exit()
