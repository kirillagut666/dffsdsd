from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import TypeVar

import pygame

T = TypeVar("T")


@dataclass(slots=True)
class SpatialHash[T]:
    cell_size: int
    _cells: dict[tuple[int, int], list[T]] = field(default_factory=lambda: defaultdict(list))

    def clear(self) -> None:
        self._cells.clear()

    def _keys(self, rect: pygame.Rect) -> Iterable[tuple[int, int]]:
        left = rect.left // self.cell_size
        right = rect.right // self.cell_size
        top = rect.top // self.cell_size
        bottom = rect.bottom // self.cell_size
        for y in range(top, bottom + 1):
            for x in range(left, right + 1):
                yield x, y

    def insert(self, item: T, rect: pygame.Rect) -> None:
        for key in self._keys(rect):
            self._cells[key].append(item)

    def query(self, rect: pygame.Rect) -> list[T]:
        found: list[T] = []
        seen: set[int] = set()
        for key in self._keys(rect):
            for item in self._cells.get(key, ()):  # tuple avoids allocation on misses
                identity = id(item)
                if identity not in seen:
                    seen.add(identity)
                    found.append(item)
        return found
