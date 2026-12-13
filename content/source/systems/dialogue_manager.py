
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

        node = self.active_dialog["nodes"].get(self.current_node)

        if node is None:
            return None

        # Копия, чтобы не изменять исходный JSON
        result = node.copy()

        # Выбираем подходящий вариант реплики
        for variant in node.get("variants", []):
            required_flags = variant.get("if_flags", [])
            forbidden_flags = variant.get("not_flags", [])

            required_items = variant.get("if_items", [])
            forbidden_items = variant.get("not_items", [])

            has_required_flags = all(
                game_state.has_flag(flag)
                for flag in required_flags
            )

            has_no_forbidden_flags = all(
                not game_state.has_flag(flag)
                for flag in forbidden_flags
            )

            has_required_items = all(
                game_state.has_item(item)
                for item in required_items
            )

            has_no_forbidden_items = all(
                not game_state.has_item(item)
                for item in forbidden_items
            )

            if (
                has_required_flags
                and has_no_forbidden_flags
                and has_required_items
                and has_no_forbidden_items
            ):
                result["text"] = variant.get("text", result.get("text", ""))

                if "sprite" in variant:
                    result["sprite"] = variant["sprite"]

                if "speaker" in variant:
                    result["speaker"] = variant["speaker"]

                break

        return result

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

            for flag in choice.get("remove_flags", []):
                game_state.flags.discard(flag)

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
