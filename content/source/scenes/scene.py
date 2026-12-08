import pygame

from registers.object_data import ObjectRegistry, GameObject
from registers.player_data import Player


class Scene:
    def __init__(self, scene_id, background=None, spawn=(100, 400)):
        self.id = scene_id
        self.background = pygame.image.load(background).convert()

        self.player = Player(*spawn)
        self.player.sprite = pygame.image.load("content/material/pm.png").convert_alpha()
        self.objects = ObjectRegistry()

    def add_object(self, obj):
        self.objects.register(obj)

    def update(self, dt):
        collidable = self.objects.get_collidable()

        print("Collidable objects:", [
            obj.name for obj in collidable
        ])

        self.player.update(dt, collidable)


    def draw(self, screen):
        if self.background:
            screen.blit(self.background, (0, 0))

        self.objects.draw(screen)
        self.player.draw(screen)