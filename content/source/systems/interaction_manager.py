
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

            candidates = [
                (
                    rect.left - player.rect.width - 4,
                    rect.centery - player.rect.height // 2
                ),
                (
                    rect.right + 4,
                    rect.centery - player.rect.height // 2
                ),
                (
                    rect.centerx - player.rect.width // 2,
                    rect.top - player.rect.height - 4
                ),
                (
                    rect.centerx - player.rect.width // 2,
                    rect.bottom + 4
                )
            ]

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

                    # Проверка головоломки с замком
                    if obj.id == "exit_door":

                        has_match = game_state.has_item("match")
                        has_knife = game_state.has_item("knife")
                        has_note = game_state.has_flag("found_lock_note")

                        if not has_match:
                            self.dialogue_manager.start("door_need_match")
                            return

                        if not has_knife:
                            self.dialogue_manager.start("door_need_knife")
                            return

                        if not has_note:
                            self.dialogue_manager.start("door_need_note")
                            return

                        # Все условия выполнены — переход
                        if obj.target_scene:
                            self.scene_manager.load(obj.target_scene)

                        return

                    # Обычная проверка required_item для остальных дверей
                    if obj.required_item:
                        if not game_state.has_item(obj.required_item):
                            self.dialogue_manager.start("door_locked")
                            return

                    if obj.target_scene:
                        self.scene_manager.load(obj.target_scene)

                    return

                if obj.interaction:
                    self.dialogue_manager.start(obj.interaction)
