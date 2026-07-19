"""Codex (OpenAI Codex CLI) agent provider."""

from __future__ import annotations

from .base import AgentLaunchConfig, AgentProvider


class CodexProvider(AgentProvider):
    id = "codex"
    display_name = "codex"
    executable_names = ("codex", "codex.exe")

    def launch_config(self) -> AgentLaunchConfig:
        return AgentLaunchConfig(
            executable="codex",
            resume_flag="--resume",
            no_replay_flag=None,
        )


__all__ = ["CodexProvider"]
