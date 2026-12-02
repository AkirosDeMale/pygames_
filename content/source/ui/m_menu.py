
import pygame


class Interface:
    def __init__(self):
        self.font = pygame.font.SysFont("consolas", 22)
        self.small_font = pygame.font.SysFont("consolas", 18)

    def draw_dialogue(self, screen, dialogue_manager):
        node = dialogue_manager.get_current()

        if not node:
            return

        width, height = screen.get_size()

        panel = pygame.Rect(30, height - 190, width - 60, 160)
        pygame.draw.rect(screen, (20, 24, 32), panel)
        pygame.draw.rect(screen, (100, 150, 180), panel, 2)

        speaker = self.font.render(
            node["speaker"], True, (100, 200, 255)
        )
        screen.blit(speaker, (panel.x + 15, panel.y + 12))

        text = self.small_font.render(
            node["text"], True, (255, 255, 255)
        )
        screen.blit(text, (panel.x + 15, panel.y + 48))

        for i, choice in enumerate(node.get("choices", [])):
            label = f"{i + 1}. {choice['text']}"
            rendered = self.small_font.render(
                label, True, (220, 220, 220)
            )
            screen.blit(
                rendered,
                (panel.x + 15, panel.y + 80 + i * 25)
            )
