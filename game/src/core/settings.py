from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from game.src.core.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TARGET_FPS


@dataclass(slots=True)
class Settings:
    resolution: tuple[int, int] = (SCREEN_WIDTH, SCREEN_HEIGHT)
    fullscreen: bool = False
    master_volume: float = 0.8
    music_volume: float = 0.6
    sfx_volume: float = 0.8
    mouse_sensitivity: float = 1.0
    fps_limit: int = TARGET_FPS
    language: str = "en"


class SettingsManager:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.settings = Settings()

    def load(self) -> Settings:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if "resolution" in data:
                data["resolution"] = tuple(data["resolution"])
            self.settings = Settings(**data)
        return self.settings

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(asdict(self.settings), indent=2), encoding="utf-8")
