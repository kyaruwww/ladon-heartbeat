"""Behavior engine for the HEARTBEAT prototype."""

from __future__ import annotations

from datetime import datetime, timezone
import re

from .state import CompanionState, HeartbeatEvent, Memory, StateStore, now_iso


class HeartbeatEngine:
    def __init__(self, store: StateStore | None = None) -> None:
        self.store = store or StateStore()
        self.state = self.store.load()

    def observe(self, message: str) -> CompanionState:
        """Update state from one user message using deliberately simple rules."""
        text = message.strip()
        lower = text.lower()
        self.state.last_interaction = now_iso()
        self.state.pulse_count += 1

        if any(word in text for word in ("开心", "喜欢", "自豪", "好耶", "哈哈")):
            self.state.mood = "bright"
            self.state.warmth = min(1.0, self.state.warmth + 0.04)
            self.state.valence = min(1.0, self.state.valence + 0.12)
            self.state.arousal = min(1.0, self.state.arousal + 0.05)
            self._event("warmth", "检测到积极表达")
        elif any(word in text for word in ("累", "难过", "烦", "焦虑", "不舒服")):
            self.state.mood = "gentle"
            self.state.energy = max(0.0, self.state.energy - 0.05)
            self.state.valence = max(-1.0, self.state.valence - 0.10)
            self.state.arousal = min(1.0, self.state.arousal + 0.03)
            self._event("care", "检测到可能需要温柔回应的表达")
        elif "Ladon" in text or "心跳" in text or "heartbeat" in lower:
            self.state.mood = "attentive"
            self.state.connection = min(1.0, self.state.connection + 0.08)
            self._event("attention", "用户提及 HEARTBEAT 或 Ladon")

        if text:
            self.state.connection = min(1.0, self.state.connection + 0.01)

        self._remember_explicit_facts(text)
        self.state.events = self.state.events[-100:]
        self.store.save(self.state)
        return self.state

    def _remember_explicit_facts(self, text: str) -> None:
        patterns = [
            r"我喜欢(?P<value>[^，。！？\n]+)",
            r"我不喜欢(?P<value>[^，。！？\n]+)",
            r"我叫(?P<value>[^，。！？\n]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if not match:
                continue
            value = match.group("value").strip()
            if "我叫" in pattern:
                self.state.user_name = value
                continue
            fact = text[: match.end()].strip()
            if not any(memory.text == fact for memory in self.state.memories):
                self.state.memories.append(Memory(text=fact, kind="preference", importance=2))

        self.state.memories = self.state.memories[-50:]

    def add_commitment(self, commitment: str) -> None:
        if commitment and commitment not in self.state.commitments:
            self.state.commitments.append(commitment)
            self._event("commitment", commitment)
            self.store.save(self.state)

    def _event(self, kind: str, detail: str) -> None:
        self.state.events.append(HeartbeatEvent(kind=kind, detail=detail))

    def pulse(self) -> dict[str, object]:
        """Return a visual pulse snapshot for a UI or animation layer."""
        return {
            "bpm": int(64 + self.state.arousal * 28 + self.state.connection * 8),
            "amplitude": round(0.35 + self.state.arousal * 0.65, 2),
            "color": "violet" if self.state.mood != "gentle" else "blue-violet",
            "label": "visual-only",
        }

    def check_in(self, now: datetime | None = None) -> str | None:
        """Return a gentle check-in only after a meaningful quiet period."""
        current = now or datetime.now(timezone.utc)
        try:
            previous = datetime.fromisoformat(self.state.last_interaction)
        except ValueError:
            return None
        hours = (current - previous).total_seconds() / 3600
        if hours < 12:
            return None
        if self.state.commitments:
            return f"想起你之前提到的：{self.state.commitments[-1]}。今天过得还好吗？"
        return "今天还好吗？不用急着回复，我只是想来和你打个招呼。"

    def status(self) -> dict[str, object]:
        return {
            "persona": self.state.persona,
            "mood": self.state.mood,
            "warmth": round(self.state.warmth, 2),
            "energy": round(self.state.energy, 2),
            "valence": round(self.state.valence, 2),
            "arousal": round(self.state.arousal, 2),
            "connection": round(self.state.connection, 2),
            "pulse": self.pulse(),
            "memory_count": len(self.state.memories),
            "event_count": len(self.state.events),
        }
