
import json
import os
import re
from datetime import datetime


class SaveManager:
    def __init__(self):
        self.directory = "content/saves"
        os.makedirs(self.directory, exist_ok=True)

    def get_saves(self):
        saves = []

        for filename in os.listdir(self.directory):
            if not filename.endswith(".json"):
                continue

            path = os.path.join(self.directory, filename)

            try:
                with open(path, "r", encoding="utf-8") as file:
                    data = json.load(file)

                saves.append({
                    "filename": filename,
                    "name": data.get("name", filename),
                    "scene": data.get("scene", "Неизвестно"),
                    "created": data.get("created", ""),
                    "path": path
                })

            except (json.JSONDecodeError, OSError):
                continue

        saves.sort(
            key=lambda save: save["created"],
            reverse=True
        )

        return saves

    def create_save(self, scene, game_state, name=None):
        saves = self.get_saves()

        numbers = []

        for save in saves:
            match = re.fullmatch(r"save_(\d+)\.json", save["filename"])

            if match:
                numbers.append(int(match.group(1)))

        next_id = max(numbers, default=0) + 1

        filename = f"save_{next_id}.json"
        path = os.path.join(self.directory, filename)

        data = {
            "name": name or f"Сохранение {next_id}",
            "created": datetime.now().isoformat(timespec="seconds"),
            "scene": scene.id,
            "player": {
                "x": scene.player.x,
                "y": scene.player.y
            },
            "inventory": list(game_state.inventory),
            "flags": list(game_state.flags)
        }

        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        return filename

    def load_save(self, filename):
        if not re.fullmatch(r"save_\d+\.json", filename):
            return None

        path = os.path.join(self.directory, filename)

        if not os.path.isfile(path):
            return None

        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)

        except (json.JSONDecodeError, OSError):
            return None

    def delete_save(self, filename):
        if not re.fullmatch(r"save_\d+\.json", filename):
            return False

        path = os.path.join(self.directory, filename)

        if os.path.isfile(path):
            os.remove(path)
            return True

        return False
