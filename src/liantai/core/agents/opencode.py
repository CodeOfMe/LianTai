"""Opencode agent provider (reads session list from the opencode SQLite DB)."""

from __future__ import annotations

from ..opencode import list_sessions as _opencode_sessions
from .base import AgentLaunchConfig, AgentProvider, AgentSession


class OpencodeProvider(AgentProvider):
    id = "opencode"
    display_name = "opencode"
    executable_names = ("opencode", "opencode.exe")

    def launch_config(self) -> AgentLaunchConfig:
        return AgentLaunchConfig(
            executable="opencode",
            resume_flag="-s",
            no_replay_flag="--no-replay",
        )

    def resume_command(self, session_id: str, no_replay: bool = False) -> str:
        # opencode's --no-replay is only valid together with --mini.
        if no_replay:
            inv = self.launch_config().invocation(session_id, no_replay=True)
            return " ".join([inv.executable, "--mini", *inv.arguments])
        return super().resume_command(session_id, no_replay=False)

    def list_sessions(self, limit: int = 100, include_archived: bool = False) -> list[AgentSession]:
        return [
            AgentSession(
                id=s.id,
                title=s.title,
                directory=s.directory,
                time_created=s.time_created,
                archived=s.archived,
                provider_id=self.id,
            )
            for s in _opencode_sessions(limit=limit, include_archived=include_archived)
        ]


__all__ = ["OpencodeProvider"]
