from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TypeVar

T = TypeVar("T")


@dataclass(slots=True)
class ObjectPool[T]:
    factory: Callable[[], T]
    reset: Callable[[T], None]
    _free: list[T] = field(default_factory=list)

    def acquire(self) -> T:
        return self._free.pop() if self._free else self.factory()

    def release(self, item: T) -> None:
        self.reset(item)
        self._free.append(item)
