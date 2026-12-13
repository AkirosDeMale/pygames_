
import pygame


class MainMenu:
    def __init__(self, save_manager):
        self.save_manager = save_manager

        self.font = pygame.font.SysFont("Arial", 30)
        self.title_font = pygame.font.SysFont("Arial", 64)
        self.small_font = pygame.font.SysFont("Arial", 18)

        self.white = (240, 240, 240)
        self.accent = (100, 170, 220)
        self.border = (170, 180, 195)

        self.buttons = []
        self.saves = []

        self.opened = True
        self.page = "main"

        self.selected_index = 0
        self.using_controller = False

        self.nav_timer = 0
        self.nav_delay = 0.2

        self.scroll = 0
        self.row_height = 65

    def get_buttons(self, screen):
        width, height = screen.get_size()

        button_width = 360
        button_height = 58
        gap = 14

        labels = [
            "Продолжить",
            "Новая игра",
            "Загрузить игру",
            "Настройки",
            "Выход"
        ]

        total_height = len(labels) * button_height + (len(labels) - 1) * gap
        start_y = height // 2 - total_height // 2 + 35

        self.buttons = []

        for i, label in enumerate(labels):
            rect = pygame.Rect(
                width // 2 - button_width // 2,
                start_y + i * (button_height + gap),
                button_width,
                button_height
            )

            self.buttons.append((rect, label))

    def draw_button(self, screen, rect, label, selected=False):
        color = self.accent if selected else self.border

        pygame.draw.rect(
            screen,
            (10, 13, 20),
            rect,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            color,
            rect,
            2 if selected else 1,
            border_radius=5
        )

        text = self.font.render(label, True, self.white)
        screen.blit(text, text.get_rect(center=rect.center))

    def draw(self, screen):
        if not self.opened:
            return

        width, height = screen.get_size()

        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((4, 7, 13, 235))
        screen.blit(overlay, (0, 0))

        if self.page == "main":
            self.get_buttons(screen)

            title = self.title_font.render(
                "UNTITLED GAME",
                True,
                self.white
            )

            screen.blit(
                title,
                title.get_rect(center=(width // 2, height // 2 - 240))
            )

            subtitle = self.small_font.render(
                "История только начинается...",
                True,
                (150, 160, 175)
            )

            screen.blit(
                subtitle,
                subtitle.get_rect(center=(width // 2, height // 2 - 190))
            )

            for i, (rect, label) in enumerate(self.buttons):
                selected = (
                    self.using_controller
                    and self.selected_index == i
                )

                hovered = (
                    rect.collidepoint(pygame.mouse.get_pos())
                    and not self.using_controller
                )

                self.draw_button(
                    screen,
                    rect,
                    label,
                    selected or hovered
                )

        elif self.page == "saves":
            self.draw_saves(screen)

    def draw_saves(self, screen):
        width, height = screen.get_size()

        title = self.title_font.render(
            "СОХРАНЕНИЯ",
            True,
            self.white
        )

        screen.blit(
            title,
            title.get_rect(center=(width // 2, 80))
        )

        self.buttons = []

        visible_height = height - 220
        visible_count = max(1, visible_height // self.row_height)

        self.saves = self.save_manager.get_saves()

        visible_saves = self.saves[
            self.scroll:self.scroll + visible_count
        ]

        for i, save in enumerate(visible_saves):
            index = i + self.scroll

            rect = pygame.Rect(
                width // 2 - 330,
                150 + i * self.row_height,
                660,
                52
            )

            selected = (
                self.using_controller
                and self.selected_index == index
            )

            pygame.draw.rect(
                screen,
                (10, 13, 20),
                rect,
                border_radius=4
            )

            pygame.draw.rect(
                screen,
                self.accent if selected else self.border,
                rect,
                2 if selected else 1,
                border_radius=4
            )

            label = (
                f"{save['name']}  |  "
                f"{save['scene']}  |  "
                f"{save['created']}"
            )

            text = self.small_font.render(
                label,
                True,
                self.white
            )

            screen.blit(
                text,
                (rect.x + 12, rect.centery - text.get_height() // 2)
            )

            self.buttons.append((rect, save["filename"]))

        if not self.saves:
            empty = self.font.render(
                "Сохранений пока нет",
                True,
                self.white
            )

            screen.blit(
                empty,
                empty.get_rect(center=(width // 2, height // 2))
            )

        back = pygame.Rect(width // 2 - 120, height - 75, 240, 48)
        self.draw_button(screen, back, "Назад")

        self.back_button = back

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
            if index == len(self.buttons):
                self.page = "main"
                self.selected_index = 0
                return None

            if 0 <= index < len(self.buttons):
                return ("load", self.buttons[index][1])

        return None

    def handle_event(self, event):
        if not self.opened:
            return None

        if event.type == pygame.MOUSEMOTION:
            self.using_controller = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.using_controller = False

            if self.page == "main":
                for i, (rect, label) in enumerate(self.buttons):
                    if rect.collidepoint(event.pos):
                        return self.activate(i)

            elif self.page == "saves":
                if self.back_button.collidepoint(event.pos):
                    self.page = "main"
                    self.selected_index = 0
                    return None

                for i, (rect, filename) in enumerate(self.buttons):
                    if rect.collidepoint(event.pos):
                        return ("load", filename)

        if event.type == pygame.MOUSEWHEEL and self.page == "saves":
            self.scroll = max(
                0,
                min(
                    max(0, len(self.saves) - 1),
                    self.scroll - event.y
                )
            )

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.page == "saves":
                    self.page = "main"
                    self.selected_index = 0
                return None

            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.activate(self.selected_index)

            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = max(0, self.selected_index - 1)

            elif event.key in (pygame.K_DOWN, pygame.K_s):
                maximum = (
                    len(self.buttons) - 1
                    if self.page == "main"
                    else len(self.saves) - 1
                )

                self.selected_index = min(
                    max(0, maximum),
                    self.selected_index + 1
                )

            if self.page == "saves":
                if event.key == pygame.K_DELETE:
                    if 0 <= self.selected_index < len(self.buttons):
                        filename = self.buttons[self.selected_index][1]
                        self.save_manager.delete_save(filename)
                        self.selected_index = max(0, self.selected_index - 1)

        return None

    def update_controller(self, joystick, dt):
        if not self.opened or joystick is None or not joystick.get_init():
            self.nav_timer = 0
            return

        axis = joystick.get_axis(1)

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

        self.using_controller = True
        self.nav_timer = self.nav_delay

    def handle_controller_confirm(self):
        return self.activate(self.selected_index)
