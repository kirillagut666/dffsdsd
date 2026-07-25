from __future__ import annotations

from dataclasses import dataclass, field

import pygame
from pygame.math import Vector2

from game.src.core.constants import COLORS, TILE_SIZE, WORLD_HEIGHT, WORLD_WIDTH
from game.src.utils.spatial_hash import SpatialHash


@dataclass(slots=True)
class TileMap:
    walls: list[pygame.Rect] = field(default_factory=list)
    doors: list[pygame.Rect] = field(default_factory=list)
    destructibles: list[pygame.Rect] = field(default_factory=list)
    loot: dict[str, list[pygame.Rect]] = field(default_factory=dict)
    spawns: list[Vector2] = field(default_factory=list)
    _hash: SpatialHash[pygame.Rect] = field(default_factory=lambda: SpatialHash[pygame.Rect](TILE_SIZE * 2))

    @classmethod
    def arena(cls) -> TileMap:
        tile_map = cls()
        for x in range(0, WORLD_WIDTH, TILE_SIZE):
            tile_map.walls.append(pygame.Rect(x, 0, TILE_SIZE, TILE_SIZE))
            tile_map.walls.append(pygame.Rect(x, WORLD_HEIGHT - TILE_SIZE, TILE_SIZE, TILE_SIZE))
        for y in range(0, WORLD_HEIGHT, TILE_SIZE):
            tile_map.walls.append(pygame.Rect(0, y, TILE_SIZE, TILE_SIZE))
            tile_map.walls.append(pygame.Rect(WORLD_WIDTH - TILE_SIZE, y, TILE_SIZE, TILE_SIZE))
        for i in range(8):
            tile_map.walls.append(pygame.Rect(360 + i * 190, 360, 96, 48))
            tile_map.destructibles.append(pygame.Rect(420 + i * 180, 900, 52, 52))
        tile_map.doors = [pygame.Rect(1120, 360, 64, 48)]
        tile_map.loot = {
            "ammo": [pygame.Rect(650, 650, 28, 28), pygame.Rect(1550, 1180, 28, 28)],
            "medkit": [pygame.Rect(820, 1120, 30, 30)],
            "armor": [pygame.Rect(1840, 680, 30, 30)],
        }
        tile_map.spawns = [Vector2(380, 700), Vector2(1800, 450), Vector2(1900, 1200), Vector2(1100, 1120), Vector2(2150, 750)]
        tile_map.rebuild_hash()
        return tile_map

    def rebuild_hash(self) -> None:
        self._hash.clear()
        for rect in self.walls + self.doors + self.destructibles:
            self._hash.insert(rect, rect)

    def collide_circle(self, position: Vector2, radius: float) -> None:
        rect = pygame.Rect(position.x - radius, position.y - radius, radius * 2, radius * 2)
        for wall in self._hash.query(rect):
            if rect.colliderect(wall):
                if abs(rect.right - wall.left) < abs(rect.left - wall.right):
                    position.x = wall.left - radius
                elif abs(rect.left - wall.right) < abs(rect.right - wall.left):
                    position.x = wall.right + radius
                if abs(rect.bottom - wall.top) < abs(rect.top - wall.bottom):
                    position.y = wall.top - radius
                elif abs(rect.top - wall.bottom) < abs(rect.bottom - wall.top):
                    position.y = wall.bottom + radius
                rect.center = position

    def draw(self, surface: pygame.Surface, offset: Vector2, visible: pygame.Rect) -> None:
        surface.fill(COLORS.black)
        grid_color = (24, 26, 32)
        for x in range(0, WORLD_WIDTH, TILE_SIZE):
            if visible.left - TILE_SIZE <= x <= visible.right + TILE_SIZE:
                pygame.draw.line(surface, grid_color, (x - offset.x, -offset.y), (x - offset.x, WORLD_HEIGHT - offset.y))
        for y in range(0, WORLD_HEIGHT, TILE_SIZE):
            if visible.top - TILE_SIZE <= y <= visible.bottom + TILE_SIZE:
                pygame.draw.line(surface, grid_color, (-offset.x, y - offset.y), (WORLD_WIDTH - offset.x, y - offset.y))
        for rect in self.walls:
            if visible.colliderect(rect):
                pygame.draw.rect(surface, COLORS.dark_gray, rect.move(-offset.x, -offset.y))
        for rect in self.doors:
            pygame.draw.rect(surface, (95, 60, 35), rect.move(-offset.x, -offset.y))
        for rect in self.destructibles:
            if visible.colliderect(rect):
                pygame.draw.rect(surface, (90, 62, 44), rect.move(-offset.x, -offset.y))
        for kind, rects in self.loot.items():
            color = {"ammo": COLORS.yellow, "medkit": COLORS.green, "armor": COLORS.blue}[kind]
            for rect in rects:
                pygame.draw.rect(surface, color, rect.move(-offset.x, -offset.y), border_radius=5)
