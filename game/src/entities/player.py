from __future__ import annotations

import math
from dataclasses import dataclass, field

import pygame
from pygame.math import Vector2

from game.src.components.stats import VitalStats
from game.src.components.transform import Transform
from game.src.core.constants import COLORS
from game.src.systems.input_manager import InputManager
from game.src.weapons.arsenal import default_arsenal
from game.src.weapons.base import Weapon
from game.src.weapons.projectile import Projectile


@dataclass(slots=True)
class Player:
    transform: Transform
    stats: VitalStats = field(default_factory=lambda: VitalStats(100, 100, 75, 35, 100, 100))
    weapons: list[Weapon] = field(default_factory=default_arsenal)
    weapon_index: int = 0
    roll_timer: float = 0.0
    hit_flash: float = 0.0

    @property
    def weapon(self) -> Weapon:
        return self.weapons[self.weapon_index]

    @property
    def rect(self) -> pygame.Rect:
        radius = int(self.transform.radius)
        return pygame.Rect(self.transform.position.x - radius, self.transform.position.y - radius, radius * 2, radius * 2)

    def update(self, dt: float, inputs: InputManager, aim_world: Vector2) -> list[Projectile]:
        self.stats.update(dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        if inputs.switch_delta:
            self.weapon_index = (self.weapon_index + inputs.switch_delta) % len(self.weapons)
        if inputs.reload_pressed:
            self.weapon.reload()
        self._move(dt, inputs)
        for weapon in self.weapons:
            weapon.update(dt)
        if inputs.shooting:
            muzzle = self.transform.position + self._aim_direction(aim_world) * 28
            return self.weapon.shoot(muzzle, aim_world, "player")
        self.weapon.release_trigger()
        return []

    def _move(self, dt: float, inputs: InputManager) -> None:
        speed = 230.0
        if inputs.sprint and self.stats.stamina > 0.0 and inputs.move_axis.length_squared() > 0.0:
            speed = 340.0
            self.stats.stamina = max(0.0, self.stats.stamina - dt * 35.0)
        if inputs.roll_pressed and self.roll_timer <= 0.0 and self.stats.stamina >= 22.0:
            self.roll_timer = 0.28
            self.stats.stamina -= 22.0
            self.stats.invulnerable_timer = max(self.stats.invulnerable_timer, 0.32)
        multiplier = 2.5 if self.roll_timer > 0.0 else 1.0
        self.roll_timer = max(0.0, self.roll_timer - dt)
        self.transform.velocity = inputs.move_axis * speed * multiplier
        self.transform.position += self.transform.velocity * dt

    def _aim_direction(self, aim_world: Vector2) -> Vector2:
        direction = aim_world - self.transform.position
        if direction.length_squared() == 0.0:
            return Vector2(1, 0)
        return direction.normalize()

    def take_damage(self, amount: float) -> None:
        if self.stats.damage(amount, 0.55) > 0.0:
            self.hit_flash = 0.12

    def draw(self, surface: pygame.Surface, offset: Vector2, aim_world: Vector2) -> None:
        screen = self.transform.position - offset
        color = COLORS.blue if self.stats.invulnerable_timer <= 0.0 else COLORS.white
        pygame.draw.circle(surface, color, screen, int(self.transform.radius))
        direction = self._aim_direction(aim_world)
        angle = math.degrees(math.atan2(direction.y, direction.x))
        barrel = screen + direction * 34
        pygame.draw.line(surface, COLORS.white, screen, barrel, 6)
        pygame.draw.arc(surface, COLORS.orange, pygame.Rect(screen.x - 22, screen.y - 22, 44, 44), 0, math.radians(angle), 3)
