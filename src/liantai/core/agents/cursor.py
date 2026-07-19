"""Cursor agent provider."""

from __future__ import annotations

from .base import AgentLaunchConfig, AgentProvider


class CursorProvider(AgentProvider):
    id = "cursor"
    display_name = "cursor"
    executable_names = ("cursor-agent", "cursor")

    def launch_config(self) -> AgentLaunchConfig:
        return AgentLaunchConfig(
            executable="cursor-agent",
            resume_flag="--resume",
            no_replay_flag=None,
        )


__all__ = ["CursorProvider"]
