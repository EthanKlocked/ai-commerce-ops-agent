
from __future__ import annotations

import json
import itertools
from dataclasses import dataclass, field
from typing import Any


_counter = itertools.count(1)


def next_event_id() -> str:
    return f"evt_{next(_counter)}"


def format_sse(event_id: str, event: str, data: dict[str, Any], retry: int = 1500) -> str:
    payload = json.dumps(data, separators=(",", ":"))
    return f"id: {event_id}\nevent: {event}\nretry: {retry}\ndata: {payload}\n\n"


@dataclass
class EventBus:
    events: list[dict[str, Any]] = field(default_factory=list)

    def publish(self, event: str, data: dict[str, Any]) -> dict[str, Any]:
        item = {"id": next_event_id(), "event": event, "data": data}
        self.events.append(item)
        return item

    def render_all_as_sse(self) -> str:
        return "".join(format_sse(event_id=e["id"], event=e["event"], data=e["data"]) for e in self.events)
