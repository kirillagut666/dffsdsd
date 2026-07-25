from __future__ import annotations

import enum
import random
from dataclasses import dataclass, field

import pygame
from pygame.math import Vector2

from game.src.components.stats import VitalStats
from game.src.components.transform import Transform
from game.src.core.constants import COLORS
from game.src.weapons.arsenal import AssaultRifle, Pistol, Shotgun, SniperRifle
from game.src.weapons.base import Weapon
from game.src.weapons.projectile import Projectile


class AIState(enum.StrEnum):
    PATROL = "patrol"
    SEEK = "seek"
    ATTACK = "attack"
    RETREAT = "retreat"
    RELOAD = "reload"


@dataclass(slots=True)
class EnemySpec:
    name: str
    health: float
    armor: float
    speed: float
    radius: float
    sight_range: float
    attack_range: float
    color: tuple[int, int, int]
    weapon: Weapon


@dataclass(slots=True)
class Enemy:
    transform: Transform
    spec: EnemySpec
    stats: VitalStats = field(init=False)
    state: AIState = AIState.PATROL
    patrol_target: Vector2 = field(default_factory=Vector2)
    decision_timer: float = 0.0

    def __post_init__(self) -> None:
        self.stats = VitalStats(self.spec.health, self.spec.health, self.spec.armor, self.spec.armor, 0, 0)
        self.patrol_target = self.transform.position.copy()

    @property
    def rect(self) -> pygame.Rect:
        radius = int(self.transform.radius)
        return pygame.Rect(self.transform.position.x - radius, self.transform.position.y - radius, radius * 2, radius * 2)

    def update(self, dt: float, player_pos: Vector2) -> list[Projectile]:
        self.stats.update(dt)
        self.spec.weapon.update(dt)
        self.decision_timer -= dt
        distance = self.transform.position.distance_to(player_pos)
        if self.spec.weapon.is_reloading:
            self.state = AIState.RELOAD
        elif self.stats.health < self.stats.max_health * 0.25 and distance < self.spec.attack_range:
            self.state = AIState.RETREAT
        elif distance < self.spec.attack_range:
            self.state = AIState.ATTACK
        elif distance < self.spec.sight_range:
            self.state = AIState.SEEK
        elif self.decision_timer <= 0.0:
            self.state = AIState.PATROL
            self.decision_timer = random.uniform(1.0, 2.4)
            self.patrol_target = self.transform.position + Vector2(random.uniform(-220, 220), random.uniform(-220, 220))
        return self._act(dt, player_pos, distance)

    def _act(self, dt: float, player_pos: Vector2, distance: float) -> list[Projectile]:
        target = self.patrol_target
        if self.state == AIState.SEEK:
            target = player_pos
        elif self.state == AIState.RETREAT:
            target = self.transform.position + (self.transform.position - player_pos)
        elif self.state == AIState.ATTACK:
            self.transform.velocity *= 0.2
            if distance > 0.0:
                return self.spec.weapon.shoot(self.transform.position, player_pos, "enemy")
        elif self.state == AIState.RELOAD:
            self.spec.weapon.reload()
            target = self.transform.position + (self.transform.position - player_pos)
        direction = target - self.transform.position
        if direction.length_squared() > 4.0:
            self.transform.velocity = direction.normalize() * self.spec.speed
            self.transform.position += self.transform.velocity * dt
        else:
            self.transform.velocity.update(0, 0)
        self.spec.weapon.release_trigger()
        return []

    def take_damage(self, amount: float) -> None:
        self.stats.damage(amount, 0.04)

    def draw(self, surface: pygame.Surface, offset: Vector2) -> None:
        screen = self.transform.position - offset
        pygame.draw.circle(surface, self.spec.color, screen, int(self.transform.radius))
        if self.state == AIState.ATTACK:
            pygame.draw.circle(surface, COLORS.red, screen, int(self.transform.radius + 5), 2)


def create_enemy(kind: str, position: Vector2) -> Enemy:
    specs = {
        "grunt": EnemySpec("Grunt", 45, 5, 130, 18, 520, 360, COLORS.red, Pistol()),
        "fast": EnemySpec("Fast", 30, 0, 210, 14, 560, 240, COLORS.orange, Pistol()),
        "heavy": EnemySpec("Heavy", 130, 80, 80, 27, 500, 300, COLORS.gray, Shotgun()),
        "sniper": EnemySpec("Sniper", 38, 10, 105, 16, 820, 690, COLORS.yellow, SniperRifle()),
        "exploder": EnemySpec("Exploder", 60, 0, 170, 20, 500, 70, (170, 60, 180), Shotgun()),
        "boss": EnemySpec("Boss", 450, 220, 95, 38, 720, 430, (130, 40, 40), AssaultRifle()),
    }
    spec = specs[kind]
    return Enemy(Transform(position.copy(), Vector2(), spec.radius), spec)
