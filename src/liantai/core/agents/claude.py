"""Claude Code agent provider."""

from __future__ import annotations

from .base import AgentLaunchConfig, AgentProvider


class ClaudeProvider(AgentProvider):
    id = "claude"
    display_name = "claude code"
    executable_names = ("claude", "claude.exe")

    def launch_config(self) -> AgentLaunchConfig:
        return AgentLaunchConfig(
            executable="claude",
            resume_flag="--resume",
            no_replay_flag=None,
        )


__all__ = ["ClaudeProvider"]
