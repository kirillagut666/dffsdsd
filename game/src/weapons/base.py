from __future__ import annotations

import math
import random
from dataclasses import dataclass

from pygame.math import Vector2

from game.src.weapons.projectile import Projectile


@dataclass(frozen=True, slots=True)
class WeaponSpec:
    name: str
    damage: float
    fire_rate: float
    reload_time: float
    recoil: float
    spread: float
    magazine: int
    ammo_reserve: int
    projectile_speed: float
    bullet_lifetime: float
    range: float
    penetration: int
    accuracy: float
    automatic: bool


class Weapon:
    def __init__(self, spec: WeaponSpec) -> None:
        self.spec = spec
        self.ammo_in_magazine = spec.magazine
        self.ammo_reserve = spec.ammo_reserve
        self.cooldown = 0.0
        self.reload_timer = 0.0
        self.trigger_released = True

    @property
    def is_reloading(self) -> bool:
        return self.reload_timer > 0.0

    @property
    def reload_progress(self) -> float:
        if not self.is_reloading:
            return 0.0
        return 1.0 - self.reload_timer / self.spec.reload_time

    def update(self, dt: float) -> None:
        self.cooldown = max(0.0, self.cooldown - dt)
        if self.reload_timer > 0.0:
            self.reload_timer = max(0.0, self.reload_timer - dt)
            if self.reload_timer == 0.0:
                needed = self.spec.magazine - self.ammo_in_magazine
                loaded = min(needed, self.ammo_reserve)
                self.ammo_in_magazine += loaded
                self.ammo_reserve -= loaded

    def reload(self) -> None:
        if self.ammo_reserve > 0 and self.ammo_in_magazine < self.spec.magazine:
            self.reload_timer = self.spec.reload_time

    def shoot(self, origin: Vector2, target: Vector2, owner: str) -> list[Projectile]:
        if self.is_reloading or self.cooldown > 0.0 or self.ammo_in_magazine <= 0:
            if self.ammo_in_magazine <= 0:
                self.reload()
            return []
        if not self.spec.automatic and not self.trigger_released:
            return []
        self.trigger_released = False
        self.cooldown = 1.0 / self.spec.fire_rate
        self.ammo_in_magazine -= 1
        return self._create_projectiles(origin, target, owner)

    def release_trigger(self) -> None:
        self.trigger_released = True

    def _create_projectiles(self, origin: Vector2, target: Vector2, owner: str) -> list[Projectile]:
        count = 8 if self.spec.name == "Shotgun" else 1
        projectiles: list[Projectile] = []
        base = target - origin
        if base.length_squared() == 0.0:
            base = Vector2(1, 0)
        angle = math.atan2(base.y, base.x)
        for _ in range(count):
            spread = random.uniform(-self.spec.spread, self.spec.spread)
            direction = Vector2(math.cos(angle + spread), math.sin(angle + spread))
            projectiles.append(
                Projectile(
                    position=origin.copy(),
                    velocity=direction * self.spec.projectile_speed,
                    damage=self.spec.damage,
                    lifetime=self.spec.bullet_lifetime,
                    radius=3,
                    owner=owner,
                    penetration=self.spec.penetration,
                )
            )
        return projectiles
