from __future__ import annotations

import pygame

from game.src.core.constants import COLORS
from game.src.entities.player import Player


class Hud:
    def __init__(self) -> None:
        self.font = pygame.font.Font(None, 24)
        self.big_font = pygame.font.Font(None, 42)

    def draw(self, surface: pygame.Surface, player: Player, enemy_count: int, elapsed: float, fps: float, objective: str) -> None:
        self._bar(surface, (24, 24), 230, player.stats.health / player.stats.max_health, COLORS.red, "HP")
        self._bar(surface, (24, 52), 230, player.stats.armor / player.stats.max_armor, COLORS.blue, "Armor")
        self._bar(surface, (24, 80), 230, player.stats.stamina / player.stats.max_stamina, COLORS.green, "Stamina")
        weapon = player.weapon
        ammo = f"{weapon.spec.name}: {weapon.ammo_in_magazine}/{weapon.ammo_reserve}"
        self._text(surface, ammo, (24, 112), COLORS.white)
        if weapon.is_reloading:
            self._bar(surface, (24, 140), 160, weapon.reload_progress, COLORS.yellow, "Reload")
        self._text(surface, f"FPS {fps:.0f}", (surface.get_width() - 110, 18), COLORS.white)
        self._text(surface, f"Enemies {enemy_count}", (surface.get_width() - 150, 44), COLORS.white)
        self._text(surface, f"Timer {elapsed:05.1f}", (surface.get_width() - 150, 70), COLORS.white)
        self._text(surface, objective, (surface.get_width() // 2 - 130, 18), COLORS.yellow)
        center = surface.get_rect().center
        pygame.draw.circle(surface, COLORS.white, center, 9, 1)
        pygame.draw.line(surface, COLORS.white, (center[0] - 14, center[1]), (center[0] - 5, center[1]))
        pygame.draw.line(surface, COLORS.white, (center[0] + 5, center[1]), (center[0] + 14, center[1]))
        self._minimap(surface, player)

    def _bar(self, surface: pygame.Surface, pos: tuple[int, int], width: int, ratio: float, color: tuple[int, int, int], label: str) -> None:
        ratio = max(0.0, min(1.0, ratio))
        rect = pygame.Rect(*pos, width, 18)
        pygame.draw.rect(surface, COLORS.dark_gray, rect)
        pygame.draw.rect(surface, color, (rect.x, rect.y, int(width * ratio), rect.h))
        pygame.draw.rect(surface, COLORS.white, rect, 1)
        self._text(surface, label, (rect.right + 8, rect.y - 1), COLORS.white)

    def _text(self, surface: pygame.Surface, text: str, pos: tuple[int, int], color: tuple[int, int, int]) -> None:
        surface.blit(self.font.render(text, True, color), pos)

    def _minimap(self, surface: pygame.Surface, player: Player) -> None:
        rect = pygame.Rect(surface.get_width() - 170, surface.get_height() - 120, 145, 95)
        pygame.draw.rect(surface, (5, 8, 12), rect)
        pygame.draw.rect(surface, COLORS.white, rect, 1)
        px = rect.x + int(player.transform.position.x / 2400 * rect.w)
        py = rect.y + int(player.transform.position.y / 1600 * rect.h)
        pygame.draw.circle(surface, COLORS.blue, (px, py), 4)
