from __future__ import annotations

import random
from dataclasses import dataclass

import pygame
from pygame.math import Vector2


@dataclass(slots=True)
class Camera:
    viewport: pygame.Rect
    world_size: tuple[int, int]
    position: Vector2
    trauma: float = 0.0

    def follow(self, target: Vector2, dt: float) -> None:
        desired = target - Vector2(self.viewport.size) / 2
        self.position += (desired - self.position) * min(1.0, dt * 8.0)
        self.position.x = max(0, min(self.position.x, self.world_size[0] - self.viewport.w))
        self.position.y = max(0, min(self.position.y, self.world_size[1] - self.viewport.h))
        self.trauma = max(0.0, self.trauma - dt * 1.8)

    def shake(self, amount: float) -> None:
        self.trauma = min(1.0, self.trauma + amount)

    @property
    def offset(self) -> Vector2:
        power = self.trauma * self.trauma * 12.0
        jitter = Vector2(random.uniform(-power, power), random.uniform(-power, power))
        return self.position - jitter

    def world_to_screen(self, point: Vector2) -> Vector2:
        return point - self.offset

    def visible_rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.position.x), int(self.position.y), *self.viewport.size)
