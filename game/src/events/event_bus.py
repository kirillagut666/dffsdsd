from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class Event:
    name: str
    payload: dict[str, Any]


Subscriber = Callable[[Event], None]


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Subscriber]] = defaultdict(list)

    def subscribe(self, event_name: str, subscriber: Subscriber) -> None:
        if subscriber not in self._subscribers[event_name]:
            self._subscribers[event_name].append(subscriber)

    def unsubscribe(self, event_name: str, subscriber: Subscriber) -> None:
        if subscriber in self._subscribers[event_name]:
            self._subscribers[event_name].remove(subscriber)

    def publish(self, event_name: str, **payload: Any) -> None:
        event = Event(event_name, payload)
        for subscriber in tuple(self._subscribers[event_name]):
            subscriber(event)
