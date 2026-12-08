
import pygame
import os


class GameCursor:
    def __init__(self, screen_size, image_path="content/material/ui/Sight_64x64_007.png"):
        self.x, self.y = pygame.mouse.get_pos()
        self.speed = 750
        self.deadzone = 0.18
        self.using_controller = False

        self.image = None

        if os.path.exists(image_path):
            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.smoothscale(self.image, (32, 32))

        #################################
        # hard coded mb
        self.shadow = None

        shadow_path = "content/material/ui/point.png"

        if os.path.exists(shadow_path):
            self.shadow = pygame.image.load(shadow_path).convert_alpha()
            self.shadow = pygame.transform.smoothscale(self.shadow, (86, 86))

            self.shadow.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
        ##################################


        self.controller_button = None
        self.controller_button_pressed = None

        controller_path = "content/material/ui/xinput/buttons/ABXY/button_xbox_digital_a_5.png"
        pressed_path = "content/material/ui/xinput/buttons/ABXY/button_xbox_digital_a_6.png"

        if os.path.exists(controller_path):
            self.controller_button = pygame.image.load(controller_path).convert_alpha()
            self.controller_button = pygame.transform.smoothscale(
                self.controller_button, (32, 32)
            )

        if os.path.exists(pressed_path):
            self.controller_button_pressed = pygame.image.load(pressed_path).convert_alpha()
            self.controller_button_pressed = pygame.transform.smoothscale(
                self.controller_button_pressed, (32, 32)
            )

        self.button_pressed_timer = 0
        self.button_pressed_duration = 0.25

        self.set_screen_size(screen_size)

    def set_screen_size(self, screen_size):
        self.width, self.height = screen_size
        self.x = max(0, min(self.x, self.width))
        self.y = max(0, min(self.y, self.height))

    def press(self):
        self.button_pressed_timer = self.button_pressed_duration
        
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

            dx = dx * abs(dx)
            dy = dy * abs(dy)

            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt

        self.x = max(0, min(self.x, self.width - 1))
        self.y = max(0, min(self.y, self.height - 1))

        self.button_pressed_timer = max(0, self.button_pressed_timer - dt)

    def draw(self, screen):
        x, y = self.pos

        if self.shadow:
            screen.blit(self.shadow, (x - 26, y - 26))

        if self.using_controller:
            if self.button_pressed_timer > 0 and self.controller_button_pressed:
                button = self.controller_button_pressed
            else:
                button = self.controller_button

            if button:
                screen.blit(button, (x + 24, y + 26))


        if self.using_controller:
            self.image = pygame.image.load("content/material/ui/Sight_64x64_007.png").convert_alpha()
            self.image = pygame.transform.smoothscale(self.image, (32, 32))
        else:
            self.image = pygame.image.load("content/material/ui/cursor.png").convert_alpha()
            self.image = pygame.transform.smoothscale(self.image, (32, 32))

        if self.image:
            screen.blit(self.image, (x, y))