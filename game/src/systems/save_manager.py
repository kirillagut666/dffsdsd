from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(slots=True)
class SaveData:
    best_time: float = 0.0
    victories: int = 0
    deaths: int = 0
    kills: int = 0


class SaveManager:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data = SaveData()

    def load(self) -> SaveData:
        if self.path.exists():
            self.data = SaveData(**json.loads(self.path.read_text(encoding="utf-8")))
        return self.data

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(asdict(self.data), indent=2), encoding="utf-8")
