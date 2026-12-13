
import pygame

from libs_constantas.col import col


class MainMenu:
    def __init__(self, save_manager, settings_menu=None):
        self.save_manager = save_manager
        self.settings_menu = settings_menu

        self.opened = True
        self.page = "main"

        self.font = pygame.font.SysFont("Arial", 21)
        self.small_font = pygame.font.SysFont("Arial", 16)
        self.title_font = pygame.font.SysFont("Arial", 27, bold=True)
        self.logo_font = pygame.font.SysFont("Arial", 23, bold=True)

        self.bg = col["bg"]
        self.text = col["text"]
        self.border = col["wall_border"]
        self.accent = col["player"]

        self.buttons = []
        self.saves = []

        self.selected_index = 0
        self.using_controller = False

        self.nav_timer = 0
        self.nav_delay = 0.2

        self.scroll = 0
        self.row_height = 58

        self.back_button = pygame.Rect(0, 0, 0, 0)

        self.settings_controls = []
        self.volume_rects = {}
        self.resolution_buttons = []
        self.fullscreen_rect = pygame.Rect(0, 0, 0, 0)

        self.dragging = None

        self.background = None

        try:
            self.background = pygame.image.load(
                "content/material/bg/bg_01.jpeg"
            ).convert()
        except (pygame.error, FileNotFoundError):
            print("Main menu background not found.")

    def draw_text(self, screen, text, position, font=None, color=None):
        font = font or self.font
        color = color or self.text

        rendered = font.render(str(text), True, color)
        screen.blit(rendered, position)

    def draw_centered(self, screen, text, rect, font=None, color=None):
        font = font or self.font
        color = color or self.text

        rendered = font.render(str(text), True, color)

        screen.blit(
            rendered,
            rendered.get_rect(center=rect.center)
        )

    def draw_panel(self, screen, rect, alpha=205):
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        panel.fill((*self.bg, alpha))

        screen.blit(panel, rect.topleft)

        pygame.draw.rect(
            screen,
            self.border,
            rect,
            1
        )

    def draw_corners(self, screen, rect, size=10):
        color = self.accent

        pygame.draw.line(
            screen, color,
            rect.topleft,
            (rect.left + size, rect.top), 2
        )

        pygame.draw.line(
            screen, color,
            rect.topleft,
            (rect.left, rect.top + size), 2
        )

        pygame.draw.line(
            screen, color,
            (rect.right, rect.top),
            (rect.right - size, rect.top), 2
        )

        pygame.draw.line(
            screen, color,
            (rect.right, rect.top),
            (rect.right, rect.top + size), 2
        )

        pygame.draw.line(
            screen, color,
            (rect.left, rect.bottom),
            (rect.left + size, rect.bottom), 2
        )

        pygame.draw.line(
            screen, color,
            (rect.left, rect.bottom),
            (rect.left, rect.bottom - size), 2
        )

        pygame.draw.line(
            screen, color,
            rect.bottomright,
            (rect.right - size, rect.bottom), 2
        )

        pygame.draw.line(
            screen, color,
            rect.bottomright,
            (rect.right, rect.bottom - size), 2
        )

    def draw_button(self, screen, rect, label, selected=False):
        hovered = (
            rect.collidepoint(pygame.mouse.get_pos())
            and not self.using_controller
        )

        active = selected or hovered

        surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        surface.fill((*self.accent, 55 if active else 18))

        screen.blit(surface, rect.topleft)

        pygame.draw.rect(
            screen,
            self.accent if active else self.border,
            rect,
            2 if active else 1
        )

        if active:
            self.draw_corners(screen, rect, 8)

        self.draw_centered(
            screen,
            label,
            rect,
            self.font,
            self.accent if active else self.text
        )

    def draw_background(self, screen):
        width, height = screen.get_size()

        if self.background:
            background = pygame.transform.smoothscale(
                self.background,
                (width, height)
            )

            screen.blit(background, (0, 0))
        else:
            screen.fill(self.bg)

        overlay = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 155))
        screen.blit(overlay, (0, 0))

    def draw_header(self, screen):
        width, height = screen.get_size()

        pygame.draw.line(
            screen,
            self.border,
            (22, 72),
            (width - 22, 72)
        )

        self.draw_text(
            screen,
            "UNTITLED GAME",
            (width - 270, 23),
            self.logo_font
        )

        titles = {
            "main": "ГЛАВНОЕ МЕНЮ",
            "saves": "СОХРАНЕНИЯ",
            "settings": "НАСТРОЙКИ"
        }

        title_rect = pygame.Rect(22, 22, 310, 48)

        self.draw_panel(screen, title_rect, 190)
        self.draw_corners(screen, title_rect)

        self.draw_text(
            screen,
            titles.get(self.page, "МЕНЮ"),
            (40, 30),
            self.title_font
        )

    def draw_footer(self, screen, hint="ENTER — ВЫБРАТЬ"):
        width, height = screen.get_size()

        y = height - 86

        pygame.draw.line(
            screen,
            self.border,
            (22, y),
            (width - 22, y)
        )

        self.back_button = pygame.Rect(
            38,
            height - 68,
            190,
            42
        )

        self.draw_button(
            screen,
            self.back_button,
            "НАЗАД"
        )

        self.draw_text(
            screen,
            hint,
            (250, height - 55),
            self.small_font
        )
    def draw_main(self, screen):
        width, height = screen.get_size()

        tabs = [
            ("Продолжить", "continue"),
            ("Новая игра", "new_game"),
            ("Сохранения", "load_menu"),
            ("Настройки", "settings"),
            ("Выход", "quit")
        ]

        self.buttons = []

        x = 38
        y = 91
        gap = 8

        tab_height = 46
        tab_width = (width - 76 - gap * 4) // 5

        for i, (label, action) in enumerate(tabs):
            rect = pygame.Rect(
                x + i * (tab_width + gap),
                y,
                tab_width,
                tab_height
            )

            self.buttons.append((rect, action))

            self.draw_button(
                screen,
                rect,
                label,
                self.selected_index == i and self.using_controller
            )

        content_y = 153
        footer_y = height - 86

        left_width = int(width * 0.53)

        left = pygame.Rect(
            38,
            content_y,
            left_width - 15,
            footer_y - content_y - 10
        )

        right = pygame.Rect(
            left.right + 20,
            content_y,
            width - left.right - 58,
            footer_y - content_y - 10
        )

        self.draw_panel(screen, left)
        self.draw_panel(screen, right)

        # Левая панель

        self.draw_text(
            screen,
            "СОСТОЯНИЕ ИГРЫ",
            (left.x + 20, left.y + 18),
            self.title_font
        )

        pygame.draw.line(
            screen,
            self.border,
            (left.x + 18, left.y + 55),
            (left.right - 18, left.y + 55)
        )

        saves = self.save_manager.get_saves()

        if saves:
            latest = saves[0]

            self.draw_text(
                screen,
                "Последнее сохранение",
                (left.x + 20, left.y + 78),
                self.small_font
            )

            self.draw_text(
                screen,
                latest["name"],
                (left.x + 20, left.y + 108)
            )

            self.draw_text(
                screen,
                f"Сцена: {latest['scene']}",
                (left.x + 20, left.y + 145),
                self.small_font
            )

            self.draw_text(
                screen,
                f"Дата: {latest['created']}",
                (left.x + 20, left.y + 172),
                self.small_font
            )

            self.draw_text(
                screen,
                f"Всего сохранений: {len(saves)}",
                (left.x + 20, left.y + 215),
                self.small_font,
                self.accent
            )
        else:
            self.draw_text(
                screen,
                "Сохранений пока нет.",
                (left.x + 20, left.y + 85)
            )

            self.draw_text(
                screen,
                "Начните новую игру, чтобы создать первое сохранение.",
                (left.x + 20, left.y + 125),
                self.small_font
            )

        # Правая панель

        self.draw_text(
            screen,
            "ИНФОРМАЦИЯ",
            (right.x + 25, right.y + 20),
            self.title_font
        )

        pygame.draw.line(
            screen,
            self.border,
            (right.x + 20, right.y + 58),
            (right.right - 20, right.y + 58)
        )

        descriptions = [
            "Продолжить — вернуться к последнему сохранению.",
            "Новая игра — начать сюжет с самого начала.",
            "Сохранения — просмотреть созданные сохранения.",
            "Настройки — изменить параметры игры.",
            "Выход — закрыть игру."
        ]

        for i, description in enumerate(descriptions):
            self.draw_text(
                screen,
                description,
                (right.x + 25, right.y + 85 + i * 43),
                self.small_font
            )

        self.draw_footer(
            screen,
            "ENTER — ВЫБРАТЬ     ESC — ВЫХОД"
        )

    def draw_saves(self, screen):
        width, height = screen.get_size()

        content = pygame.Rect(
            38,
            91,
            width - 76,
            height - 180
        )

        self.draw_panel(screen, content)

        self.draw_text(
            screen,
            "СПИСОК СОХРАНЕНИЙ",
            (content.x + 20, content.y + 17),
            self.title_font
        )

        pygame.draw.line(
            screen,
            self.border,
            (content.x + 20, content.y + 58),
            (content.right - 20, content.y + 58)
        )

        self.saves = self.save_manager.get_saves()
        self.buttons = []

        list_y = content.y + 75
        available_height = content.height - 120

        visible_count = max(
            1,
            available_height // self.row_height
        )

        self.scroll = max(
            0,
            min(
                self.scroll,
                max(0, len(self.saves) - visible_count)
            )
        )

        visible = self.saves[
            self.scroll:self.scroll + visible_count
        ]

        for i, save in enumerate(visible):
            index = self.scroll + i

            rect = pygame.Rect(
                content.x + 20,
                list_y + i * self.row_height,
                content.width - 40,
                48
            )

            self.buttons.append((rect, save["filename"]))

            selected = (
                self.using_controller
                and self.selected_index == index
            )

            label = (
                f"{save['name']}  |  "
                f"{save['scene']}  |  "
                f"{save['created']}"
            )

            self.draw_button(
                screen,
                rect,
                label,
                selected
            )

        if not self.saves:
            self.draw_text(
                screen,
                "Сохранения отсутствуют.",
                (content.x + 25, list_y + 15)
            )

        self.draw_footer(
            screen,
            "DELETE — УДАЛИТЬ     ESC — НАЗАД"
        )

    def draw_slider(self, screen, label, value, rect, selected=False):
        self.draw_text(
            screen,
            f"{label}: {int(value * 100)}%",
            (rect.x, rect.y - 30),
            self.font
        )

        pygame.draw.rect(
            screen,
            self.border,
            rect
        )

        fill = pygame.Rect(
            rect.x,
            rect.y,
            int(rect.width * value),
            rect.height
        )

        pygame.draw.rect(
            screen,
            self.accent,
            fill
        )

        knob_x = rect.x + int(rect.width * value)

        pygame.draw.circle(
            screen,
            self.text,
            (knob_x, rect.centery),
            9
        )

        if selected:
            pygame.draw.rect(
                screen,
                self.accent,
                rect.inflate(18, 25),
                1
            )

    def draw_settings(self, screen):
        if self.settings_menu is None:
            self.draw_text(
                screen,
                "Меню настроек не подключено.",
                (60, 120)
            )
            return

        settings = self.settings_menu
        width, height = screen.get_size()

        content = pygame.Rect(
            38,
            91,
            width - 76,
            height - 180
        )

        self.draw_panel(screen, content)

        self.draw_text(
            screen,
            "НАСТРОЙКИ ИГРЫ",
            (content.x + 20, content.y + 17),
            self.title_font
        )

        pygame.draw.line(
            screen,
            self.border,
            (content.x + 20, content.y + 58),
            (content.right - 20, content.y + 58)
        )

        settings.volume_rects.clear()
        settings.resolution_buttons = []
        self.settings_controls = []

        # Музыка

        music_rect = pygame.Rect(
            content.x + 35,
            content.y + 115,
            min(420, content.width - 120),
            12
        )

        self.draw_slider(
            screen,
            "Громкость музыки",
            settings.settings["music_volume"],
            music_rect,
            settings.selected_index == 0 and self.using_controller
        )

        settings.volume_rects["music_volume"] = music_rect
        self.settings_controls.append(music_rect)

        sfx_rect = pygame.Rect(
            content.x + 35,
            content.y + 215,
            min(420, content.width - 120),
            12
        )

        self.draw_slider(
            screen,
            "Громкость эффектов",
            settings.settings["sfx_volume"],
            sfx_rect,
            settings.selected_index == 1 and self.using_controller
        )

        settings.volume_rects["sfx_volume"] = sfx_rect
        self.settings_controls.append(sfx_rect)


        resolution_y = content.y + 315

        self.draw_text(
            screen,
            "Разрешение экрана",
            (content.x + 35, resolution_y),
            self.font
        )

        left = pygame.Rect(
            content.x + 35,
            resolution_y + 40,
            55,
            42
        )

        right = pygame.Rect(
            content.x + 420,
            resolution_y + 40,
            55,
            42
        )

        settings.resolution_buttons = [left, right]

        self.draw_button(
            screen,
            left,
            "<",
            settings.selected_index == 2 and self.using_controller
        )

        self.draw_button(
            screen,
            right,
            ">",
            settings.selected_index == 2 and self.using_controller
        )

        resolution = settings.settings["resolution"]

        self.draw_centered(
            screen,
            f"{resolution[0]} x {resolution[1]}",
            pygame.Rect(
                left.right + 10,
                left.y,
                right.left - left.right - 20,
                left.height
            )
        )
        fullscreen = pygame.Rect(
            content.x + 35,
            resolution_y + 110,
            min(420, content.width - 70),
            45
        )

        fullscreen_label = (
            "Полноэкранный режим: ВКЛ"
            if settings.settings["fullscreen"]
            else "Полноэкранный режим: ВЫКЛ"
        )

        self.draw_button(
            screen,
            fullscreen,
            fullscreen_label,
            settings.selected_index == 3 and self.using_controller
        )

        settings.fullscreen_rect = fullscreen

        self.settings_controls.extend([
            left,
            right,
            fullscreen
        ])

        self.draw_footer(
            screen,
            "СТРЕЛКИ — ИЗМЕНИТЬ     ESC — НАЗАД"
        )

    def draw(self, screen):
        if not self.opened:
            return

        pygame.mouse.set_visible(True)

        self.draw_background(screen)
        self.draw_header(screen)

        if self.page == "main":
            self.draw_main(screen)

        elif self.page == "saves":
            self.draw_saves(screen)

        elif self.page == "settings":
            self.draw_settings(screen)

    def activate(self, index):
        if self.page == "main":
            actions = [
                "continue",
                "new_game",
                "load_menu",
                "settings",
                "quit"
            ]

            if 0 <= index < len(actions):
                return actions[index]

        elif self.page == "saves":
            if 0 <= index < len(self.buttons):
                return ("load", self.buttons[index][1])

        return None

    def open_settings(self):
        if self.settings_menu is None:
            return

        self.page = "settings"
        self.selected_index = 0
        self.settings_menu.opened = True
        self.settings_menu.using_controller = False

    def close_settings(self):
        if self.settings_menu:
            self.settings_menu.opened = False
            self.settings_menu.dragging = None

        self.page = "main"
        self.selected_index = 0
    def handle_settings_event(self, event):
        settings = self.settings_menu

        if settings is None:
            return None

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_F1):
                self.close_settings()
                return None

            if event.key in (pygame.K_UP, pygame.K_w):
                settings.selected_index = (
                    settings.selected_index - 1
                ) % 4

            elif event.key in (pygame.K_DOWN, pygame.K_s):
                settings.selected_index = (
                    settings.selected_index + 1
                ) % 4

            elif event.key in (
                pygame.K_LEFT,
                pygame.K_a,
                pygame.K_RIGHT,
                pygame.K_d
            ):
                direction = (
                    -1 if event.key in (pygame.K_LEFT, pygame.K_a)
                    else 1
                )

                new_screen = settings.change_selected_value(direction)

                if new_screen is not None:
                    return ("display", new_screen)

            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                new_screen = settings.handle_controller_confirm()

                if new_screen is not None:
                    return ("display", new_screen)

            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            settings.using_controller = False

            if self.back_button.collidepoint(event.pos):
                self.close_settings()
                return None

            for name, rect in settings.volume_rects.items():
                if rect.inflate(0, 28).collidepoint(event.pos):
                    settings.dragging = name

                    settings.selected_index = (
                        0 if name == "music_volume" else 1
                    )

                    value = (
                        event.pos[0] - rect.x
                    ) / rect.width

                    settings.set_volume(name, value)
                    return None

            if settings.resolution_buttons:
                if settings.resolution_buttons[0].collidepoint(event.pos):
                    new_screen = settings.change_resolution(-1)
                    return ("display", new_screen)

                if settings.resolution_buttons[1].collidepoint(event.pos):
                    new_screen = settings.change_resolution(1)
                    return ("display", new_screen)

            if settings.fullscreen_rect.collidepoint(event.pos):
                new_screen = settings.toggle_fullscreen()
                return ("display", new_screen)

        if event.type == pygame.MOUSEMOTION and settings.dragging:
            rect = settings.volume_rects.get(settings.dragging)

            if rect:
                value = (
                    event.pos[0] - rect.x
                ) / rect.width

                settings.set_volume(settings.dragging, value)

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            settings.dragging = None

        return None
    def handle_event(self, event):
        if not self.opened:
            return None

        if event.type == pygame.MOUSEMOTION:
            self.using_controller = False

        if self.page == "settings":
            return self.handle_settings_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.using_controller = False

            if self.page == "main":
                for i, (rect, action) in enumerate(self.buttons):
                    if rect.collidepoint(event.pos):
                        return action

            elif self.page == "saves":
                if self.back_button.collidepoint(event.pos):
                    self.page = "main"
                    self.selected_index = 0
                    return None

                for rect, filename in self.buttons:
                    if rect.collidepoint(event.pos):
                        return ("load", filename)

        if event.type == pygame.MOUSEWHEEL and self.page == "saves":
            self.scroll -= event.y

            visible_count = max(
                1,
                (self.back_button.top - 180) // self.row_height
            )

            self.scroll = max(
                0,
                min(
                    max(0, len(self.saves) - visible_count),
                    self.scroll
                )
            )

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.page == "saves":
                    self.page = "main"
                    self.selected_index = 0

                else:
                    return "quit"

                return None

            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.activate(self.selected_index)

            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = max(
                    0,
                    self.selected_index - 1
                )

            elif event.key in (pygame.K_DOWN, pygame.K_s):
                maximum = (
                    4 if self.page == "main"
                    else len(self.saves) - 1
                )

                self.selected_index = min(
                    max(0, maximum),
                    self.selected_index + 1
                )

            if self.page == "saves" and event.key == pygame.K_DELETE:
                if 0 <= self.selected_index < len(self.buttons):
                    filename = self.buttons[self.selected_index][1]

                    self.save_manager.delete_save(filename)

                    self.selected_index = max(
                        0,
                        self.selected_index - 1
                    )

        return None

    def update_controller(self, joystick, dt):
        if not self.opened or joystick is None or not joystick.get_init():
            self.nav_timer = 0
            return

        if self.page == "settings":
            self.settings_menu.update_controller(joystick, dt)
            return

        axis = joystick.get_axis(1)

        hat_y = 0

        if joystick.get_numhats() > 0:
            _, hat_y = joystick.get_hat(0)

        if hat_y:
            axis = -hat_y

        if abs(axis) < 0.55:
            self.nav_timer = 0
            return

        self.nav_timer -= dt

        if self.nav_timer > 0:
            return

        direction = 1 if axis > 0 else -1

        if self.page == "main":
            maximum = 4
        else:
            maximum = len(self.saves) - 1

        self.selected_index = max(
            0,
            min(maximum, self.selected_index + direction)
        )

        if self.page == "saves":
            visible_count = max(
                1,
                (self.back_button.top - 180) // self.row_height
            )

            if self.selected_index < self.scroll:
                self.scroll = self.selected_index

            elif self.selected_index >= self.scroll + visible_count:
                self.scroll = self.selected_index - visible_count + 1

        self.using_controller = True
        self.nav_timer = self.nav_delay

    def handle_controller_confirm(self):
        if self.page == "settings":
            new_screen = self.settings_menu.handle_controller_confirm()

            if new_screen is not None:
                return ("display", new_screen)

            return None

        return self.activate(self.selected_index)
