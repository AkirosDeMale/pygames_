
import pygame
from libs_constantas.col import col


class Interface:
    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 22)
        self.small_font = pygame.font.SysFont("Arial", 18)

    def draw_dialogue(self, screen, dialogue_manager):
        node = dialogue_manager.get_current()

        if not node:
            return

        width, height = screen.get_size()

        panel = pygame.Rect(30, height - 190, width - 60, 160)
        panel_surface = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        panel_surface.fill(col["dialog_main"])
        
        screen.blit(panel_surface, panel.topleft)

        speaker = self.font.render(f"⁌ {node["speaker"]}", True, col["dialog_speaker"])
        screen.blit(speaker, (panel.x + 15, panel.y + 12))
        text = self.small_font.render(node["text"], True, (col["text"]))
        screen.blit(text, (panel.x + 15, panel.y + 48))
        for i, choice in enumerate(node.get("choices", [])):
            label = f"• {choice['text']}"
            rendered = self.small_font.render(
                label, True, (220, 220, 220)
            )
            screen.blit(
                rendered,
                (panel.x + 15, panel.y + 80 + i * 25)
            )
