"""Persistent state for the HEARTBEAT prototype."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Memory:
    text: str
    kind: str = "context"
    importance: int = 1
    created_at: str = field(default_factory=now_iso)
    last_seen: str = field(default_factory=now_iso)


@dataclass
class HeartbeatEvent:
    """An auditable state transition, rather than a claim of real feeling."""

    kind: str
    detail: str
    created_at: str = field(default_factory=now_iso)


@dataclass
class CompanionState:
    persona: str = "Ladon"
    user_name: str = ""
    mood: str = "calm"
    warmth: float = 0.72
    energy: float = 0.65
    valence: float = 0.20
    arousal: float = 0.35
    connection: float = 0.50
    pulse_count: int = 0
    last_interaction: str = field(default_factory=now_iso)
    memories: list[Memory] = field(default_factory=list)
    events: list[HeartbeatEvent] = field(default_factory=list)
    commitments: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CompanionState":
        memories = [Memory(**item) for item in raw.get("memories", [])]
        events = [HeartbeatEvent(**item) for item in raw.get("events", [])]
        return cls(
            persona=raw.get("persona", "Ladon"),
            user_name=raw.get("user_name", ""),
            mood=raw.get("mood", "calm"),
            warmth=float(raw.get("warmth", 0.72)),
            energy=float(raw.get("energy", 0.65)),
            valence=float(raw.get("valence", 0.20)),
            arousal=float(raw.get("arousal", 0.35)),
            connection=float(raw.get("connection", 0.50)),
            pulse_count=int(raw.get("pulse_count", 0)),
            last_interaction=raw.get("last_interaction", now_iso()),
            memories=memories,
            events=events,
            commitments=list(raw.get("commitments", [])),
        )


class StateStore:
    def __init__(self, path: str | Path = "heartbeat/data/state.json") -> None:
        self.path = Path(path)

    def load(self) -> CompanionState:
        if not self.path.exists():
            return CompanionState()
        return CompanionState.from_dict(json.loads(self.path.read_text(encoding="utf-8")))

    def save(self, state: CompanionState) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(state.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
