import pygame

from registers.object_data import ObjectRegistry, GameObject
from registers.player_data import Player


class Scene:
    def __init__(self, scene_id, background=None, spawn=(100, 400)):
        self.id = scene_id
        self.background = pygame.image.load(background).convert()

        self.player = Player(*spawn,sprite_path="pm.png")
        self.objects = ObjectRegistry()

    def add_object(self, obj):
        self.objects.register(obj)

    def update(self, dt):
        collidable = self.objects.get_collidable()
        self.player.update(dt, collidable)

    def draw(self, screen):
        if self.background:
            self.background = pygame.transform.scale(self.background, screen.get_size())
            screen.blit(self.background, (0, 0))

        self.objects.draw(screen)
        self.player.draw(screen)