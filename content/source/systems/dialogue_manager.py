
import json
from systems.game_state import game_state

class DialogueManager:
    def __init__(self, path):
        with open(path, "r", encoding="utf-8") as file:
            self.dialogs = json.load(file)

        self.active_dialog = None
        self.current_node = None

    def start(self, dialog_id):
        if dialog_id not in self.dialogs:
            return

        self.active_dialog = self.dialogs[dialog_id]
        self.current_node = self.active_dialog["start"]

    def get_current(self):
        if self.active_dialog is None or self.current_node is None:
            return None

        return self.active_dialog["nodes"].get(self.current_node)

    
    def choose(self, index):
        node = self.get_current()

        if not node:
            return

        choices = node.get("choices", [])

        if choices:
            if not 0 <= index < len(choices):
                return

            choice = choices[index]

            for item in choice.get("give_items", []):
                game_state.give_item(item)

            for flag in choice.get("set_flags", []):
                game_state.set_flag(flag)

            for item in choice.get("remove_items", []):
                game_state.remove_item(item)

            self.current_node = choice.get("next")

        else:
            self.current_node = node.get("next")

        if self.current_node is None:
            self.active_dialog = None


    def close(self):
        self.active_dialog = None
        self.current_node = None
