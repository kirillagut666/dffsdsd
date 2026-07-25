from __future__ import annotations

from pathlib import Path

import pygame
from pygame.math import Vector2

from game.src.components.transform import Transform
from game.src.core.constants import COLORS, SCREEN_HEIGHT, SCREEN_WIDTH, WORLD_HEIGHT, WORLD_WIDTH
from game.src.core.settings import SettingsManager
from game.src.effects.particles import ParticleSystem
from game.src.enemies.enemy import Enemy, create_enemy
from game.src.entities.player import Player
from game.src.events.event_bus import EventBus
from game.src.maps.tile_map import TileMap
from game.src.resources.resource_manager import ResourceManager
from game.src.systems.audio_manager import AudioManager
from game.src.systems.camera import Camera
from game.src.systems.input_manager import InputManager
from game.src.systems.save_manager import SaveManager
from game.src.ui.hud import Hud
from game.src.weapons.projectile import Projectile


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.root = Path(__file__).resolve().parents[2]
        self.settings_manager = SettingsManager(self.root / "settings.json")
        self.settings = self.settings_manager.load()
        flags = pygame.FULLSCREEN if self.settings.fullscreen else 0
        self.screen = pygame.display.set_mode(self.settings.resolution, flags)
        pygame.display.set_caption("DFFSDSD: Neon Breach")
        self.clock = pygame.time.Clock()
        self.resources = ResourceManager(self.root / "assets")
        self.audio = AudioManager(self.resources, self.settings)
        self.events = EventBus()
        self.inputs = InputManager()
        self.save_manager = SaveManager(self.root / "save" / "slot1.json")
        self.save_manager.load()
        self.map = TileMap.arena()
        self.camera = Camera(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), (WORLD_WIDTH, WORLD_HEIGHT), Vector2())
        self.player = Player(Transform(Vector2(240, 240), Vector2(), 20))
        self.enemies: list[Enemy] = [create_enemy(kind, self.map.spawns[index % len(self.map.spawns)]) for index, kind in enumerate(("grunt", "fast", "heavy", "sniper", "exploder", "boss"))]
        self.projectiles: list[Projectile] = []
        self.particles = ParticleSystem()
        self.hud = Hud()
        self.running = True
        self.paused = False
        self.elapsed = 0.0
        self.victory = False
        self.game_over = False

    def run(self) -> None:
        while self.running:
            dt = min(1.0 / 30.0, self.clock.tick(self.settings.fps_limit) / 1000.0)
            self.inputs.process()
            if self.inputs.quit_requested:
                self.running = False
            if self.inputs.pause_pressed:
                self.paused = not self.paused
            if not self.paused and not self.game_over and not self.victory:
                self.update(dt)
            self.draw()
        self.settings_manager.save()
        self.save_manager.save()
        pygame.quit()

    def update(self, dt: float) -> None:
        self.elapsed += dt
        aim_world = self.inputs.mouse_position + self.camera.offset
        self.projectiles.extend(self.player.update(dt, self.inputs, aim_world))
        self.map.collide_circle(self.player.transform.position, self.player.transform.radius)
        for enemy in self.enemies:
            self.projectiles.extend(enemy.update(dt, self.player.transform.position))
            self.map.collide_circle(enemy.transform.position, enemy.transform.radius)
        self._update_projectiles(dt)
        self.enemies = [enemy for enemy in self.enemies if not enemy.stats.dead]
        self.particles.update(dt)
        self.camera.follow(self.player.transform.position, dt)
        if self.player.stats.dead:
            self.game_over = True
            self.save_manager.data.deaths += 1
        if not self.enemies:
            self.victory = True
            self.save_manager.data.victories += 1
            best = self.save_manager.data.best_time
            self.save_manager.data.best_time = self.elapsed if best == 0.0 else min(best, self.elapsed)

    def _update_projectiles(self, dt: float) -> None:
        for projectile in self.projectiles:
            projectile.update(dt)
            if projectile.owner == "player":
                for enemy in self.enemies:
                    if not enemy.stats.dead and projectile.rect.colliderect(enemy.rect):
                        enemy.take_damage(projectile.damage)
                        self.particles.burst(projectile.position, COLORS.red, 10, 160)
                        self.camera.shake(0.08)
                        projectile.penetration -= 1
                        if enemy.stats.dead:
                            self.save_manager.data.kills += 1
                        if projectile.penetration <= 0:
                            projectile.alive = False
                            break
            elif projectile.rect.colliderect(self.player.rect):
                self.player.take_damage(projectile.damage)
                self.particles.burst(projectile.position, COLORS.blue, 8, 120)
                self.camera.shake(0.16)
                projectile.alive = False
            for wall in self.map.walls + self.map.doors:
                if projectile.rect.colliderect(wall):
                    self.particles.burst(projectile.position, COLORS.gray, 6, 110)
                    projectile.alive = False
                    break
        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]

    def draw(self) -> None:
        offset = self.camera.offset
        visible = self.camera.visible_rect()
        self.map.draw(self.screen, offset, visible)
        aim_world = self.inputs.mouse_position + offset
        for projectile in self.projectiles:
            projectile.draw(self.screen, offset)
        for enemy in self.enemies:
            enemy.draw(self.screen, offset)
        self.player.draw(self.screen, offset, aim_world)
        self.particles.draw(self.screen, offset)
        self._lighting_overlay()
        objective = "Eliminate all hostiles"
        self.hud.draw(self.screen, self.player, len(self.enemies), self.elapsed, self.clock.get_fps(), objective)
        if self.paused:
            self._center_text("PAUSED - ESC to resume", COLORS.yellow)
        if self.game_over:
            self._center_text("GAME OVER", COLORS.red)
        if self.victory:
            self._center_text("VICTORY", COLORS.green)
        pygame.display.flip()

    def _lighting_overlay(self) -> None:
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 74))
        pygame.draw.circle(overlay, (0, 0, 0, 0), self.player.transform.position - self.camera.offset, 230)
        self.screen.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)

    def _center_text(self, text: str, color: tuple[int, int, int]) -> None:
        font = pygame.font.Font(None, 76)
        image = font.render(text, True, color)
        self.screen.blit(image, image.get_rect(center=self.screen.get_rect().center))
