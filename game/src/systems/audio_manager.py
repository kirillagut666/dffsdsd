from __future__ import annotations

import pygame

from game.src.core.settings import Settings
from game.src.resources.resource_manager import ResourceManager


class AudioManager:
    def __init__(self, resources: ResourceManager, settings: Settings) -> None:
        self.resources = resources
        self.settings = settings
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self.apply_settings(settings)

    def apply_settings(self, settings: Settings) -> None:
        self.settings = settings
        pygame.mixer.music.set_volume(settings.master_volume * settings.music_volume)

    def play_sound(self, name: str, volume: float = 1.0) -> None:
        try:
            sound = self.resources.sound(name)
        except FileNotFoundError:
            return
        sound.set_volume(self.settings.master_volume * self.settings.sfx_volume * volume)
        sound.play()
