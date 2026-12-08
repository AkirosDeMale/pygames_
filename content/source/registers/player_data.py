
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

            bounds = self.sprite.get_bounding_rect()

            if bounds.width > 0 and bounds.height > 0:
                self.sprite = self.sprite.subsurface(bounds).copy()

            self.sprite = pygame.transform.scale(self.sprite, (142,256))

        self.rect = pygame.Rect(round(x), round(y), 142,256)

    def move_to(self, position):
        self.target = position

    def _collides_with(self, objects):
        return any(
            obj.is_collide and self.rect.colliderect(obj.rect)
            for obj in objects
        )

    def update(self, dt, objects=()):
        if self.target is None:
            return

        dx = self.target[0] - self.x
        dy = self.target[1] - self.y

        distance = (dx * dx + dy * dy) ** 0.5

        if distance <= 3:
            self.target = None
            return

        step = min(self.speed * dt, distance)

        move_x = dx / distance * step
        move_y = dy / distance * step

        old_x = self.x
        self.x += move_x
        self.rect.x = round(self.x)

        if self._collides_with(objects):
            self.x = old_x
            self.rect.x = round(self.x)

        old_y = self.y
        self.y += move_y
        self.rect.y = round(self.y)

        if self._collides_with(objects):
            self.y = old_y
            self.rect.y = round(self.y)

        if self.x == old_x and self.y == old_y:
            self.target = None

    def draw(self, screen):
        if self.sprite:
            pygame.draw.rect(screen, (255, 0, 0), self.rect, 1)
            screen.blit(self.sprite, self.rect.topleft)
        else:
            pygame.draw.rect(screen, (50, 180, 255), self.rect)
