
import pygame
import json
import os


class SettingsMenu:
    RESOLUTIONS = [
        (800, 600),
        (1280, 720),
        (1600, 900),
        (1920, 1080)
    ]

    def __init__(self):
        self.path = "content/data/settings.json"

        self.settings = {
            "resolution": [1920, 1080],
            "fullscreen": False,
            "music_volume": 0.7,
            "sfx_volume": 0.8
        }

        self.opened = False
        self.font = pygame.font.SysFont("Arial", 28)
        self.small_font = pygame.font.SysFont("Arial", 20)

        self.white = (240, 240, 240)
        self.border = (190, 200, 215)
        self.accent = (100, 170, 220)

        self.load()
        self.apply_audio()

        self.resolution_buttons = []
        self.volume_rects = {}

    def load(self):
        if not os.path.exists(self.path):
            self.save()
            return

        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.settings.update(data)

        except (json.JSONDecodeError, OSError):
            print("Не удалось загрузить настройки.")

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(
                self.settings,
                file,
                indent=4,
                ensure_ascii=False
            )

    def apply_audio(self):
        music = self.settings["music_volume"]
        pygame.mixer.music.set_volume(music)

    def set_volume(self, name, value):
        value = max(0.0, min(1.0, value))

        self.settings[name] = value

        if name == "music_volume":
            pygame.mixer.music.set_volume(value)

        self.save()

    def apply_display(self):
        width, height = self.settings["resolution"]

        flags = pygame.FULLSCREEN if self.settings["fullscreen"] else 0

        return pygame.display.set_mode(
            (width, height),
            flags
        )

    def change_resolution(self, direction):
        current = tuple(self.settings["resolution"])

        try:
            index = self.RESOLUTIONS.index(current)
        except ValueError:
            index = 0

        index = (index + direction) % len(self.RESOLUTIONS)

        self.settings["resolution"] = list(
            self.RESOLUTIONS[index]
        )

        self.save()
        return self.apply_display()

    def toggle_fullscreen(self):
        self.settings["fullscreen"] = not self.settings["fullscreen"]

        self.save()
        return self.apply_display()

    def draw_button(self, screen, rect, text, selected=False):
        color = self.accent if selected else self.border

        pygame.draw.rect(
            screen,
            (10, 13, 20, 235),
            rect,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            color,
            rect,
            2,
            border_radius=5
        )

        label = self.font.render(text, True, self.white)

        screen.blit(
            label,
            label.get_rect(center=rect.center)
        )

    def draw_slider(self, screen, name, label, value, rect):
        text = self.small_font.render(
            f"{label}: {int(value * 100)}%",
            True,
            self.white
        )

        screen.blit(text, (rect.x, rect.y - 32))

        pygame.draw.rect(
            screen,
            (70, 75, 85),
            rect,
            border_radius=5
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
            fill,
            border_radius=5
        )

        knob_x = rect.x + int(rect.width * value)

        pygame.draw.circle(
            screen,
            self.white,
            (knob_x, rect.centery),
            10
        )

        self.volume_rects[name] = rect

    def draw(self, screen):
        if not self.opened:
            return

        width, height = screen.get_size()

        overlay = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 175))
        screen.blit(overlay, (0, 0))

        panel = pygame.Rect(
            width // 2 - 300,
            height // 2 - 260,
            600,
            520
        )

        pygame.draw.rect(
            screen,
            (8, 11, 18),
            panel,
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            self.border,
            panel,
            2,
            border_radius=8
        )

        title = self.font.render(
            "НАСТРОЙКИ",
            True,
            self.white
        )

        screen.blit(
            title,
            title.get_rect(
                center=(width // 2, panel.y + 45)
            )
        )

        # Громкость
        self.volume_rects.clear()

        music_rect = pygame.Rect(
            panel.x + 90,
            panel.y + 135,
            420,
            12
        )

        sfx_rect = pygame.Rect(
            panel.x + 90,
            panel.y + 220,
            420,
            12
        )

        self.draw_slider(
            screen,
            "music_volume",
            "Музыка",
            self.settings["music_volume"],
            music_rect
        )

        self.draw_slider(
            screen,
            "sfx_volume",
            "Звуковые эффекты",
            self.settings["sfx_volume"],
            sfx_rect
        )

        # Разрешение
        resolution = self.settings["resolution"]

        label = self.small_font.render(
            "Разрешение",
            True,
            self.white
        )

        screen.blit(
            label,
            (panel.x + 90, panel.y + 290)
        )

        self.resolution_buttons = []

        left = pygame.Rect(
            panel.x + 90,
            panel.y + 325,
            55,
            45
        )

        right = pygame.Rect(
            panel.x + 455,
            panel.y + 325,
            55,
            45
        )

        self.draw_button(screen, left, "<")
        self.draw_button(screen, right, ">")

        resolution_text = self.font.render(
            f"{resolution[0]} x {resolution[1]}",
            True,
            self.white
        )

        screen.blit(
            resolution_text,
            resolution_text.get_rect(
                center=(panel.centerx, left.centery)
            )
        )

        self.resolution_buttons = [left, right]

        # Полноэкранный режим
        fullscreen_rect = pygame.Rect(
            panel.x + 90,
            panel.y + 395,
            420,
            45
        )

        fullscreen_text = (
            "Полноэкранный режим: ВКЛ"
            if self.settings["fullscreen"]
            else "Полноэкранный режим: ВЫКЛ"
        )

        self.draw_button(
            screen,
            fullscreen_rect,
            fullscreen_text
        )

        self.fullscreen_rect = fullscreen_rect

        hint = self.small_font.render(
            "F1 / ESC — закрыть настройки",
            True,
            (160, 165, 175)
        )

        screen.blit(
            hint,
            hint.get_rect(
                center=(panel.centerx, panel.bottom - 25)
            )
        )

    def handle_event(self, event):
        if not self.opened:
            return None

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_F1):
                self.opened = False

            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.volume_rects.items():
                if rect.inflate(0, 25).collidepoint(event.pos):
                    value = (event.pos[0] - rect.x) / rect.width
                    self.set_volume(name, value)
                    return None

            if self.resolution_buttons:
                if self.resolution_buttons[0].collidepoint(event.pos):
                    return self.change_resolution(-1)

                if self.resolution_buttons[1].collidepoint(event.pos):
                    return self.change_resolution(1)

            if self.fullscreen_rect.collidepoint(event.pos):
                return self.toggle_fullscreen()

        if event.type == pygame.MOUSEMOTION:
            for name, rect in self.volume_rects.items():
                if rect.inflate(0, 25).collidepoint(event.pos):
                    value = (event.pos[0] - rect.x) / rect.width
                    self.set_volume(name, value)

        return None
