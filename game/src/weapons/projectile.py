from __future__ import annotations

from dataclasses import dataclass

import pygame
from pygame.math import Vector2

from game.src.core.constants import COLORS


@dataclass(slots=True)
class Projectile:
    position: Vector2
    velocity: Vector2
    damage: float
    lifetime: float
    radius: int
    owner: str
    penetration: int
    alive: bool = True

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.position.x - self.radius, self.position.y - self.radius, self.radius * 2, self.radius * 2)

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.lifetime -= dt
        self.alive = self.alive and self.lifetime > 0.0

    def draw(self, surface: pygame.Surface, offset: Vector2) -> None:
        start = self.position - offset
        end = start - self.velocity.normalize() * 12 if self.velocity.length_squared() else start
        pygame.draw.line(surface, COLORS.yellow, start, end, 3)
