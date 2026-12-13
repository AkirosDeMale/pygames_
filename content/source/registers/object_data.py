
import pygame
import os


class GameObject:
    def __init__(
        self,
        object_id,
        name,
        position,
        sprite_path=None,
        object_type="object",
        interaction=None,
        size=None,
        is_collide=False,
        required_item=None,
        target_scene=None
    ):
        self.id = object_id
        self.name = name
        self.type = object_type
        self.interaction = interaction
        self.is_collide = bool(is_collide)
        self.required_item = required_item
        self.target_scene = target_scene
        
        self.sprite = None

        if sprite_path:
            path = os.path.join("content/material", sprite_path)
            self.sprite = pygame.image.load(path).convert_alpha()

            if size:
                self.sprite = pygame.transform.scale(self.sprite, size)

        if self.sprite:
            self.rect = self.sprite.get_rect(topleft=position)
        else:
            self.rect = pygame.Rect(*position, *(size or (60, 60)))

    def draw(self, screen):
        if self.sprite:
            screen.blit(self.sprite, self.rect)


class ObjectRegistry:
    def __init__(self):
        self.objects = {}

    def register(self, *args, **kwargs):
        obj = GameObject(*args, **kwargs)
        self.objects[obj.id] = obj
        return obj

    def get(self, object_id):
        return self.objects.get(object_id)

    def get_at(self, position):
        for obj in reversed(list(self.objects.values())):
            if obj.rect.collidepoint(position):
                return obj
        return None

    def get_collidable(self):
        return [
            obj for obj in self.objects.values()
            if obj.is_collide
        ]

    def draw(self, screen):
        for obj in self.objects.values():
            obj.draw(screen)

    def clear(self):
        self.objects.clear()
