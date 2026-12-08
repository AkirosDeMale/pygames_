
import pygame
import os


class GameCursor:
    def __init__(self, screen_size, image_path="content/material/ui/512.png"):
        self.x, self.y = pygame.mouse.get_pos()
        self.speed = 750
        self.deadzone = 0.18
        self.using_controller = False

        self.image = None

        if os.path.exists(image_path):
            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.smoothscale(self.image, (32, 32))

        self.set_screen_size(screen_size)

    def set_screen_size(self, screen_size):
        self.width, self.height = screen_size
        self.x = max(0, min(self.x, self.width))
        self.y = max(0, min(self.y, self.height))

    @property
    def pos(self):
        return int(self.x), int(self.y)

    def update_mouse(self, pos):
        self.x, self.y = pos
        self.using_controller = False

    def update_controller(self, joystick, dt):
        if joystick is None or not joystick.get_init():
            return

        dx = joystick.get_axis(0)
        dy = joystick.get_axis(1)

        if abs(dx) < self.deadzone:
            dx = 0

        if abs(dy) < self.deadzone:
            dy = 0

        if dx != 0 or dy != 0:
            self.using_controller = True

            # Небольшая коррекция скорости около центра стика
            dx = dx * abs(dx)
            dy = dy * abs(dy)

            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt

        self.x = max(0, min(self.x, self.width - 1))
        self.y = max(0, min(self.y, self.height - 1))

    def draw(self, screen):
        if self.image:
            screen.blit(self.image, self.pos)
        else:
            # Запасной курсор, если PNG не найден
            x, y = self.pos
            pygame.draw.polygon(
                screen,
                (230, 245, 245),
                [(x, y), (x, y + 20), (x + 6, y + 15),
                 (x + 11, y + 25), (x + 15, y + 22),
                 (x + 10, y + 12), (x + 19, y + 12)]
            )
            pygame.draw.polygon(
                screen, (20, 30, 35),
                [(x, y), (x, y + 20), (x + 6, y + 15),
                 (x + 11, y + 25), (x + 15, y + 22),
                 (x + 10, y + 12), (x + 19, y + 12)],
                1
            )
