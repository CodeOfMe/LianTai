"""Gemini CLI agent provider."""

from __future__ import annotations

from .base import AgentLaunchConfig, AgentProvider


class GeminiProvider(AgentProvider):
    id = "gemini"
    display_name = "gemini"
    executable_names = ("gemini", "gemini.exe")

    def launch_config(self) -> AgentLaunchConfig:
        return AgentLaunchConfig(
            executable="gemini",
            resume_flag="--resume",
            no_replay_flag=None,
        )


__all__ = ["GeminiProvider"]
