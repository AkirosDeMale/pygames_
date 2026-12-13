import json
import pygame

from scenes.scene import Scene
from registers.object_data import GameObject


class SceneManager:
    def __init__(self, scene_directory):
        self.scene_directory = scene_directory
        self.current_scene = None

    def load(self, scene_id):
        path = f"{self.scene_directory}/{scene_id}.json"

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        scene = Scene(
            data["id"],
            data.get("background"),
            data.get("spawn", [100, 400])
        )

        
        
        for item in data.get("objects", []):
            collide = item.get("is_collide", False)
            
            scene.objects.register(
                object_id=item["id"],
                name=item["name"],
                position=item["rect"][:2],
                sprite_path=item.get("sprite_path"),
                object_type=item.get("type", "object"),
                interaction=item.get("interaction"),
                size=item["rect"][2:4],
                is_collide=collide,
                required_item=item.get("required_item"),
                target_scene=item.get("target_scene")
            )
            #scene.add_object(obj)

        self.current_scene = scene
        return scene
