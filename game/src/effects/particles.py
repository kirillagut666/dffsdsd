from __future__ import annotations

import random
from dataclasses import dataclass

import pygame
from pygame.math import Vector2


@dataclass(slots=True)
class Particle:
    position: Vector2
    velocity: Vector2
    color: tuple[int, int, int]
    radius: float
    lifetime: float

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.velocity *= 0.92
        self.lifetime -= dt
        self.radius = max(0.0, self.radius - dt * 8.0)

    def draw(self, surface: pygame.Surface, offset: Vector2) -> None:
        if self.lifetime > 0.0 and self.radius > 0.0:
            pygame.draw.circle(surface, self.color, self.position - offset, int(self.radius))


class ParticleSystem:
    def __init__(self) -> None:
        self.particles: list[Particle] = []

    def burst(self, position: Vector2, color: tuple[int, int, int], count: int, speed: float) -> None:
        for _ in range(count):
            direction = Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
            if direction.length_squared() == 0.0:
                direction.update(1, 0)
            self.particles.append(Particle(position.copy(), direction.normalize() * random.uniform(speed * 0.2, speed), color, random.uniform(2, 6), random.uniform(0.25, 0.8)))

    def update(self, dt: float) -> None:
        for particle in self.particles:
            particle.update(dt)
        self.particles = [particle for particle in self.particles if particle.lifetime > 0.0 and particle.radius > 0.0]

    def draw(self, surface: pygame.Surface, offset: Vector2) -> None:
        for particle in self.particles:
            particle.draw(surface, offset)
