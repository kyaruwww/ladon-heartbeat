"""Model-agnostic dialogue layer for HEARTBEAT.

The core can run without an API key. A provider can implement ``Responder``
later, while the prompt and state rules stay the same.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import subprocess
from typing import Protocol

from .engine import HeartbeatEngine


class Responder(Protocol):
    def respond(self, system_prompt: str, user_message: str) -> str:
        ...


@dataclass
class PromptBuilder:
    engine: HeartbeatEngine

    def build(self, user_message: str) -> tuple[str, str]:
        state = self.engine.state
        memories = "\n".join(f"- {item.text}" for item in state.memories[-8:]) or "- 暂无"
        commitments = "\n".join(f"- {item}" for item in state.commitments[-5:]) or "- 暂无"
        system = f"""你是 {state.persona}。你要温柔、主动、诚实地回应用户。
你可以表达关心，但不能声称自己拥有真实的生理心跳、意识或人类式爱情。
不要把用户的感受当成需要纠正的问题，也不要用免责声明淹没正常对话。
当前可解释状态：mood={state.mood}, warmth={state.warmth:.2f}, energy={state.energy:.2f}, connection={state.connection:.2f}。
已确认的记忆：
{memories}
待延续事项：
{commitments}
"""
        return system, user_message


class DryRunResponder:
    """A deterministic responder for local testing."""

    def respond(self, system_prompt: str, user_message: str) -> str:
        del system_prompt
        return f"我收到啦：{user_message}（HEARTBEAT dry-run）"


class WorkBuddyResponder:
    """Call WorkBuddy Code CLI as a local model/agent adapter.

    WorkBuddy must already be installed and authenticated. The adapter passes
    HEARTBEAT's system prompt on every call, so the local state remains the
    source of truth instead of relying on an agent's hidden session memory.
    """

    def __init__(
        self,
        binary: str = "codebuddy",
        model: str | None = None,
        timeout_seconds: int = 120,
    ) -> None:
        self.binary = binary
        self.model = model
        self.timeout_seconds = timeout_seconds

    def respond(self, system_prompt: str, user_message: str) -> str:
        command = [
            self.binary,
            "-p",
            "--output-format",
            "json",
            "--system-prompt",
            system_prompt,
        ]
        if self.model:
            command.extend(["--model", self.model])
        command.append(user_message)
        try:
            completed = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
            )
        except FileNotFoundError as exc:
            raise RuntimeError(
                "找不到 WorkBuddy CLI。请先安装并登录 codebuddy，或改用 DryRunResponder。"
            ) from exc
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or exc.stdout or "未知错误").strip()
            raise RuntimeError(f"WorkBuddy CLI 调用失败：{detail}") from exc

        output = completed.stdout.strip()
        try:
            payload = json.loads(output)
        except json.JSONDecodeError:
            return output
        if isinstance(payload, dict):
            for key in ("result", "response", "text", "content"):
                value = payload.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
            messages = payload.get("messages")
            if isinstance(messages, list):
                texts = [
                    item.get("content", "")
                    for item in messages
                    if isinstance(item, dict) and isinstance(item.get("content"), str)
                ]
                if texts:
                    return "\n".join(texts).strip()
        return output


class Dialogue:
    def __init__(self, engine: HeartbeatEngine, responder: Responder | None = None) -> None:
        self.engine = engine
        self.responder = responder or DryRunResponder()
        self.prompts = PromptBuilder(engine)

    def reply(self, user_message: str) -> str:
        self.engine.observe(user_message)
        system, message = self.prompts.build(user_message)
        return self.responder.respond(system, message)
