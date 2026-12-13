
import pygame


class Interface:
    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 27)
        self.speaker_font = pygame.font.SysFont("Arial", 29)
        self.choice_font = pygame.font.SysFont("Arial", 25)
        self.small_font = pygame.font.SysFont("Arial", 16)

        self.white = (245, 245, 245)
        self.border = (210, 215, 220)
        self.selected = (180, 215, 255)

        self.choice_rects = []
        self.hovered_choice = -1

        self.selected_choice = 0
        self.using_controller = False

        self.axis_direction = 0
        self.axis_repeat_timer = 0
        self.axis_repeat_delay = 0.28

        self.sprite_cache = {} # некая оптимизация?

    def move_choice(self, direction, dialogue_manager):
        node = dialogue_manager.get_current()

        if not node:
            return

        choices = node.get("choices", [])

        if not choices:
            return

        self.selected_choice = (
            self.selected_choice + direction
        ) % len(choices)

        self.using_controller = True


    def update_controller(self, joystick, dt, dialogue_manager):
        if joystick is None or not joystick.get_init():
            return

        node = dialogue_manager.get_current()

        if not node:
            return

        choices = node.get("choices", [])

        if not choices:
            return

        axis = joystick.get_axis(1)

        if abs(axis) < 0.55:
            self.axis_direction = 0
            self.axis_repeat_timer = 0
            return

        direction = 1 if axis > 0 else -1

        if direction != self.axis_direction:
            self.axis_direction = direction
            self.move_choice(direction, dialogue_manager)
            self.axis_repeat_timer = self.axis_repeat_delay
        else:
            self.axis_repeat_timer -= dt

            if self.axis_repeat_timer <= 0:
                self.move_choice(direction, dialogue_manager)
                self.axis_repeat_timer = 0.14


    def handle_controller_confirm(self, dialogue_manager):
        node = dialogue_manager.get_current()

        if not node:
            return

        choices = node.get("choices", [])

        if choices:
            index = max(0, min(self.selected_choice, len(choices) - 1))
            dialogue_manager.choose(index)
        else:
            dialogue_manager.choose(0)
    def draw_panel(self, screen, rect, alpha=190):
        surface = pygame.Surface(
            (rect.width, rect.height),
            pygame.SRCALPHA
        )

        surface.fill((5, 8, 12, alpha))

        pygame.draw.rect(
            surface,
            self.border,
            surface.get_rect(),
            1
        )

        screen.blit(surface, rect.topleft)

    def draw_wrapped_text(self, screen, text, font, color, rect):
        words = text.split()
        lines = []
        current = ""

        for word in words:
            test = current + (" " if current else "") + word

            if font.size(test)[0] <= rect.width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word

        if current:
            lines.append(current)

        y = rect.y

        for line in lines:
            rendered = font.render(line, True, color)
            screen.blit(rendered, (rect.x, y))
            y += font.get_linesize()

    def draw_dialogue(self, screen, dialogue_manager):
        node = dialogue_manager.get_current()

        self.choice_rects.clear()

        if not node:
            return

        width, height = screen.get_size()

        panel = pygame.Rect(
            38,
            height - 190,
            width - 76,
            155
        )

        self.draw_speaker(screen, node, panel)
        self.draw_panel(screen, panel, 205)

        speaker = node.get("speaker", "")

        if speaker:
            name_width = max(
                180,
                self.speaker_font.size(speaker)[0] + 55
            )

            name_rect = pygame.Rect(
                panel.x,
                panel.y - 32,
                name_width,
                52
            )

            self.draw_panel(screen, name_rect, 225)

            speaker_text = self.speaker_font.render(
                speaker,
                True,
                self.white
            )

            screen.blit(
                speaker_text,
                (name_rect.x + 30, name_rect.y + 8)
            )

        # Основной текст
        text_rect = pygame.Rect(
            panel.x + 42,
            panel.y + 42,
            panel.width - 80,
            85
        )

        self.draw_wrapped_text(
            screen,
            node.get("text", ""),
            self.font,
            self.white,
            text_rect
        )

        # Варианты ответа
        choices = node.get("choices", [])

        if not choices:
            self.draw_controls(screen, width, height)
            return

        choice_width = min(750, width - 100)
        choice_height = 55
        gap = 14

        total_height = (
            len(choices) * choice_height
            + (len(choices) - 1) * gap
        )

        start_y = max(
            30,
            (height - total_height) // 2 - 20
        )

        mouse_pos = pygame.mouse.get_pos()

        for i, choice in enumerate(choices):
            rect = pygame.Rect(
                (width - choice_width) // 2,
                start_y + i * (choice_height + gap),
                choice_width,
                choice_height
            )

            hovered = (
                rect.collidepoint(mouse_pos)
                if not self.using_controller
                else False
            )

            selected = (
                self.selected_choice == i
                if self.using_controller
                else hovered
            )

            surface = pygame.Surface(
                rect.size,
                pygame.SRCALPHA
            )

            alpha = 205 if selected else 170
            surface.fill((5, 8, 12, alpha))

            color = self.selected if selected else self.white

            pygame.draw.rect(
                surface,
                color if selected else self.border,
                surface.get_rect(),
                2 if selected else 1,
                border_radius=4
            )

            screen.blit(surface, rect.topleft)

            if selected:
                arrow = self.choice_font.render(
                    "▶",
                    True,
                    self.white
                )
                screen.blit(
                    arrow,
                    (rect.x + 18, rect.centery - arrow.get_height() // 2)
                )

            label = self.choice_font.render(
                choice.get("text", ""),
                True,
                color
            )

            screen.blit(
                label,
                (
                    rect.centerx - label.get_width() // 2,
                    rect.centery - label.get_height() // 2
                )
            )

            self.choice_rects.append(rect)

        self.draw_controls(screen, width, height)

    def draw_controls(self, screen, width, height):
        labels = ["▶  Авто", "▤  Журнал", "≫  Пропустить", "☰  Меню"]

        x = width - 460
        y = height - 43

        for label in labels:
            rendered = self.small_font.render(
                label,
                True,
                (190, 195, 205)
            )

            screen.blit(rendered, (x, y))
            x += rendered.get_width() + 25

    def draw_speaker(self, screen, node, panel):
        sprite_path = node.get("sprite")

        if not sprite_path:
            return

        if sprite_path not in self.sprite_cache:
            try:
                path = "content/material/" + sprite_path

                image = pygame.image.load(path).convert_alpha()
                self.sprite_cache[sprite_path] = image

            except (pygame.error, FileNotFoundError):
                self.sprite_cache[sprite_path] = None
                print(f"Speaker sprite not found: {sprite_path}")

        sprite = self.sprite_cache[sprite_path]

        if sprite is None:
            return

        width, height = screen.get_size()

        max_height = int(height * 0.78)
        max_width = int(width * 0.42)

        original_width, original_height = sprite.get_size()

        scale = min(
            max_width / original_width,
            max_height / original_height
        )

        new_size = (
            max(1, int(original_width * scale)),
            max(1, int(original_height * scale))
        )

        scaled = pygame.transform.smoothscale(sprite, new_size)

        x = width - scaled.get_width() - 35
        y = panel.y - scaled.get_height() + 5

        screen.blit(scaled, (x, y))

    def handle_click(self, position, dialogue_manager):
        self.using_controller = False
        node = dialogue_manager.get_current()

        if not node:
            return False

        choices = node.get("choices", [])

        if choices:
            for i, rect in enumerate(self.choice_rects):
                if rect.collidepoint(position):
                    dialogue_manager.choose(i)
                    return True

            return True

        dialogue_manager.choose(0)
        return True

    def handle_key(self, key, dialogue_manager):
        node = dialogue_manager.get_current()

        if not node:
            return False

        choices = node.get("choices", [])

        if pygame.K_1 <= key <= pygame.K_9:
            index = key - pygame.K_1

            if index < len(choices):
                dialogue_manager.choose(index)

            return True

        if key in (pygame.K_RETURN, pygame.K_SPACE):
            if not choices:
                dialogue_manager.choose(0)

            return True

        return False
