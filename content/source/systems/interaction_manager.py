from systems.game_state import game_state

class InteractionManager:
    def __init__(self, dialogue_manager, scene_manager):
        self.dialogue_manager = dialogue_manager
        self.scene_manager = scene_manager
        self.pending_object = None

    def click(self, scene, position):
        obj = scene.objects.get_at(position)

        if obj:
            self.pending_object = obj

            player = scene.player
            rect = obj.rect

            # Четыре позиции рядом с объектом
            candidates = [
                (rect.left - player.rect.width - 4,
                 rect.centery - player.rect.height // 2),

                (rect.right + 4,
                 rect.centery - player.rect.height // 2),

                (rect.centerx - player.rect.width // 2,
                 rect.top - player.rect.height - 4),

                (rect.centerx - player.rect.width // 2,
                 rect.bottom + 4)
            ]

            # Выбираем ближайшую позицию
            target = min(
                candidates,
                key=lambda p: (
                    (p[0] - player.x) ** 2 +
                    (p[1] - player.y) ** 2
                )
            )

            player.move_to(target)

        else:
            self.pending_object = None
            scene.player.move_to(position)

    def update(self, scene):
        if self.pending_object is None:
            return

        player = scene.player
        obj = self.pending_object

        if player.target is None:
            self.pending_object = None
            if player.rect.inflate(10, 10).colliderect(obj.rect):
                if obj.type == "door":
                    if obj.required_item:
                        if not game_state.has_item(obj.required_item):
                            self.dialogue_manager.start("door_locked")
                            return

                    # Переход на следующую сцену
                    if obj.target_scene:
                        self.scene_manager.load(obj.target_scene)

                    return
                
                if obj.interaction:
                    self.dialogue_manager.start(obj.interaction)
