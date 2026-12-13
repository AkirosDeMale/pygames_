
import pygame
import math


class Player:
    def __init__(self, x, y, speed=250, sprite_path=None):
        self.x = float(x)
        self.y = float(y)
        self.speed = speed
        self.target = None

        self.width = 90
        self.height = 160

        self.rect = pygame.Rect(
            round(x),
            round(y),
            self.width,
            self.height
        )

        self.animation_time = 0
        self.animation_frame = 0
        self.step_interval = 0.12

        self.walking = False
        self.direction = 1

        self.color = (5, 5, 7)

    def move_to(self, position):
        self.target = position

    def _collides_with(self, objects):
        return any(
            obj.is_collide and self.rect.colliderect(obj.rect)
            for obj in objects
        )

    def update(self, dt, objects=()):
        self.walking = False

        if self.target is None:
            self.animation_frame = 0
            self.animation_time = 0
            return

        dx = self.target[0] - self.x
        dy = self.target[1] - self.y

        distance = math.hypot(dx, dy)

        if distance <= 3:
            self.target = None
            self.animation_frame = 0
            self.animation_time = 0
            return

        step = min(self.speed * dt, distance)

        move_x = dx / distance * step
        move_y = dy / distance * step

        old_x = self.x
        old_y = self.y

        self.x += move_x
        self.rect.x = round(self.x)

        if self._collides_with(objects):
            self.x = old_x
            self.rect.x = round(self.x)

        self.y += move_y
        self.rect.y = round(self.y)

        if self._collides_with(objects):
            self.y = old_y
            self.rect.y = round(self.y)

        moved = self.x != old_x or self.y != old_y

        if moved:
            self.walking = True
            self.animation_time += dt

            while self.animation_time >= self.step_interval:
                self.animation_time -= self.step_interval
                self.animation_frame = 1 - self.animation_frame
        else:
            self.target = None
            self.animation_frame = 0
            self.animation_time = 0

    def draw(self, screen):
        x = self.rect.centerx
        y = self.rect.top

        if self.walking:
            step = 9 if self.animation_frame == 1 else -9
        else:
            step = 0

        def rect(px, py, w, h):
            return pygame.Rect(
                int(x + px),
                int(y + py),
                int(w),
                int(h)
            )

        # Голова
        pygame.draw.rect(
            screen,
            self.color,
            rect(-18, 0, 36, 36)
        )

        # Тело
        pygame.draw.rect(
            screen,
            self.color,
            rect(-24, 38, 48, 60)
        )

        # Руки
        pygame.draw.rect(
            screen,
            self.color,
            rect(-36, 40 + step, 12, 52)
        )

        pygame.draw.rect(
            screen,
            self.color,
            rect(24, 40 - step, 12, 52)
        )

        # Ноги
        pygame.draw.rect(
            screen,
            self.color,
            rect(-18, 98, 16, 48 + step)
        )

        pygame.draw.rect(
            screen,
            self.color,
            rect(2, 98, 16, 48 - step)
        )

        # Ступни
        pygame.draw.rect(
            screen,
            self.color,
            rect(-22, 144 + step, 22, 12)
        )

        pygame.draw.rect(
            screen,
            self.color,
            rect(2, 144 - step, 22, 12)
        )
