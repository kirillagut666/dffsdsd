from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class VitalStats:
    max_health: float
    health: float
    max_armor: float
    armor: float
    max_stamina: float
    stamina: float
    invulnerable_timer: float = 0.0
    dead: bool = False

    def update(self, dt: float) -> None:
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)
        if not self.dead:
            self.stamina = min(self.max_stamina, self.stamina + dt * 18.0)

    def damage(self, amount: float, iframe: float = 0.18) -> float:
        if self.dead or self.invulnerable_timer > 0.0:
            return 0.0
        absorbed = min(self.armor, amount * 0.55)
        self.armor -= absorbed
        health_damage = amount - absorbed
        self.health = max(0.0, self.health - health_damage)
        self.invulnerable_timer = iframe
        self.dead = self.health <= 0.0
        return health_damage

    def heal(self, amount: float) -> None:
        if not self.dead:
            self.health = min(self.max_health, self.health + amount)

    def restore_armor(self, amount: float) -> None:
        self.armor = min(self.max_armor, self.armor + amount)
