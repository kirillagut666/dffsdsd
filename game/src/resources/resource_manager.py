from __future__ import annotations

from pathlib import Path

import pygame


class ResourceManager:
    def __init__(self, asset_root: Path) -> None:
        self.asset_root = asset_root
        self._images: dict[str, pygame.Surface] = {}
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._fonts: dict[tuple[str | None, int], pygame.font.Font] = {}

    def image(self, name: str, alpha: bool = True) -> pygame.Surface:
        key = f"{name}:{alpha}"
        if key not in self._images:
            path = self.asset_root / "images" / name
            surface = pygame.image.load(path)
            self._images[key] = surface.convert_alpha() if alpha else surface.convert()
        return self._images[key]

    def sound(self, name: str) -> pygame.mixer.Sound:
        if name not in self._sounds:
            self._sounds[name] = pygame.mixer.Sound(self.asset_root / "sounds" / name)
        return self._sounds[name]

    def font(self, size: int, name: str | None = None) -> pygame.font.Font:
        key = (name, size)
        if key not in self._fonts:
            path = self.asset_root / "fonts" / name if name else None
            self._fonts[key] = pygame.font.Font(path, size)
        return self._fonts[key]

    def make_surface(
        self, key: str, size: tuple[int, int], color: tuple[int, int, int, int]
    ) -> pygame.Surface:
        if key not in self._images:
            surface = pygame.Surface(size, pygame.SRCALPHA)
            surface.fill(color)
            self._images[key] = surface.convert_alpha()
        return self._images[key]
