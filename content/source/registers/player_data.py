
import pygame
import os


class Player:
    def __init__(self, x, y, speed=250, sprite_path=None):
        self.x = float(x)
        self.y = float(y)
        self.speed = speed
        self.target = None

        self.sprite = None

        if sprite_path:
            path = os.path.join("content/material", sprite_path)

            self.sprite = pygame.image.load(path).convert_alpha()

            # Обрезаем прозрачные края
            bounds = self.sprite.get_bounding_rect()

            if bounds.width > 0 and bounds.height > 0:
                self.sprite = self.sprite.subsurface(bounds).copy()

            # Масштабируем до размера игрока
            self.sprite = pygame.transform.scale(
                self.sprite, (32, 64)
            )

        self.rect = pygame.Rect(x, y, 32, 64)

    def move_to(self, position):
        self.target = position

    def update(self, dt):
        if self.target is None:
            return

        dx = self.target[0] - self.x
        dy = self.target[1] - self.y

        distance = (dx ** 2 + dy ** 2) ** 0.5

        if distance <= 3:
            self.target = None
            return

        step = min(self.speed * dt, distance)

        self.x += dx / distance * step
        self.y += dy / distance * step

        self.rect.topleft = (round(self.x), round(self.y))

    def draw(self, screen):
        if self.sprite:
            screen.blit(self.sprite, self.rect)
        else:
            pygame.draw.rect(screen, (50, 180, 255), self.rect)
