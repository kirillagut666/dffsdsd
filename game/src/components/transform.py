from __future__ import annotations

from dataclasses import dataclass

from pygame.math import Vector2


@dataclass(slots=True)
class Transform:
    position: Vector2
    velocity: Vector2
    radius: float
    rotation: float = 0.0
