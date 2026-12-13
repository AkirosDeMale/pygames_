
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

            if not player.rect.inflate(10, 10).colliderect(obj.rect):
                return

            if obj.id == "exit_door":
                if not game_state.has_item("match"):
                    self.dialogue_manager.start("door_need_match")
                    return

                if not game_state.has_item("knife"):
                    self.dialogue_manager.start("door_need_knife")
                    return

                if not game_state.has_flag("found_lock_note"):
                    self.dialogue_manager.start("door_need_note")
                    return

                if obj.target_scene:
                    self.scene_manager.load(obj.target_scene)

                return

            if obj.id == "maintenance_exit":
                if not game_state.has_flag("power_restored"):
                    self.dialogue_manager.start("maintenance_exit_locked")
                    return

                if obj.target_scene:
                    self.scene_manager.load(obj.target_scene)

                return

            if obj.id == "power_panel":
                if not game_state.has_flag("read_maintenance_note"):
                    self.dialogue_manager.start("maintenance_exit_locked")
                    return

                if not game_state.has_flag("cable_repaired"):
                    self.dialogue_manager.start("damaged_cable")
                    return

                if not game_state.has_item("fuse"):
                    self.dialogue_manager.start("maintenance_toolbox")
                    return

                self.dialogue_manager.start("power_panel")
                return

            if obj.id == "damaged_cable":
                if not game_state.has_item("insulating_tape"):
                    self.dialogue_manager.start("maintenance_toolbox")
                    return

                self.dialogue_manager.start("damaged_cable")
                return

            if obj.type == "door":
                if obj.required_item:
                    if not game_state.has_item(obj.required_item):
                        self.dialogue_manager.start("door_locked")
                        return

                if obj.target_scene:
                    self.scene_manager.load(obj.target_scene)

                return

            if obj.interaction:
                self.dialogue_manager.start(obj.interaction)
