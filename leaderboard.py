import json
import os

from settings import MAX_NAME_LENGTH

# Saved next to the code, so it works no matter which folder you launch from
SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leaderboard.json")
MAX_ENTRIES = 10


class Leaderboard:
    def __init__(self, path=SAVE_PATH):
        self.path = path
        self.entries = self._load()

    def _load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            # Missing or corrupted file: start fresh instead of crashing
            return []

        if not isinstance(data, list):
            return []

        # Don't trust the file blindly; someone may have edited it by hand
        entries = []
        for item in data:
            if isinstance(item, dict) and isinstance(item.get("score"), int):
                entries.append({
                    "name": str(item.get("name", "Player"))[:MAX_NAME_LENGTH],
                    "score": item["score"],
                    "mode": str(item.get("mode", "single")),
                })
        return self._top(entries)

    @staticmethod
    def _top(entries):
        # sort() is stable, so on a tie the older score keeps the higher rank
        entries.sort(key=lambda entry: entry["score"], reverse=True)
        return entries[:MAX_ENTRIES]

    @property
    def best_score(self):
        return self.entries[0]["score"] if self.entries else 0

    def qualifies(self, score):
        if score <= 0:
            return False
        return len(self.entries) < MAX_ENTRIES or score > self.entries[-1]["score"]

    def add(self, name, score, mode):
        self.entries.append({"name": name, "score": score, "mode": mode})
        self.entries = self._top(self.entries)
        self._save()

    def _save(self):
        # Write to a temp file, then swap it in. If the game is closed
        # mid-write, the old leaderboard is still intact.
        temp_path = self.path + ".tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(self.entries, file, indent=2)
            os.replace(temp_path, self.path)
        except OSError as error:
            print(f"Could not save leaderboard: {error}")