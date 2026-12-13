
class GameState:
    def __init__(self):
        self.inventory = set()
        self.flags = set()

    def give_item(self, item):
        self.inventory.add(item)

    def has_item(self, item):
        return item in self.inventory

    def remove_item(self, item):
        self.inventory.discard(item)

    def set_flag(self, flag):
        self.flags.add(flag)

    def has_flag(self, flag):
        return flag in self.flags


game_state = GameState()
