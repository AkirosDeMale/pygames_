
class InteractionManager:
    def __init__(self, dialogue_manager):
        self.dialogue_manager = dialogue_manager
        self.pending_object = None

    def click(self, scene, position):
        obj = scene.objects.get_at(position)

        if obj:
            self.pending_object = obj
            target_x = obj.rect.centerx - scene.player.rect.width // 2
            target_y = obj.rect.bottom - scene.player.rect.height

            scene.player.move_to((target_x, target_y))
        else:
            self.pending_object = None
            scene.player.move_to(position)

    def update(self, scene):
        if self.pending_object is None:
            return

        if scene.player.target is None:
            obj = self.pending_object
            self.pending_object = None

            if obj.interaction:
                self.dialogue_manager.start(obj.interaction)
