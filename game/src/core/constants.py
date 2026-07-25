from __future__ import annotations

from dataclasses import dataclass


SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
WORLD_WIDTH = 2400
WORLD_HEIGHT = 1600
TILE_SIZE = 48
TARGET_FPS = 144
FIXED_DT = 1.0 / 120.0


@dataclass(frozen=True, slots=True)
class Colors:
    black: tuple[int, int, int] = (12, 12, 16)
    white: tuple[int, int, int] = (235, 238, 245)
    red: tuple[int, int, int] = (214, 63, 63)
    green: tuple[int, int, int] = (94, 201, 112)
    blue: tuple[int, int, int] = (77, 151, 230)
    yellow: tuple[int, int, int] = (242, 198, 73)
    gray: tuple[int, int, int] = (74, 78, 87)
    dark_gray: tuple[int, int, int] = (34, 36, 44)
    orange: tuple[int, int, int] = (239, 133, 67)


COLORS = Colors()
