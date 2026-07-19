"""AI agent CLI providers (opencode, codex, claude, cursor, gemini, ...).

Modeled after muxy's `AIAgentLaunchProvider` / `AIAgentLaunchConfiguration`:
each provider knows its executable name, headless/resume arguments, and how
to enumerate its sessions. LianTai uses this to compose a single command
that resumes a given agent's session inside the freshly activated shell.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

from ..platform import which


@dataclass
class AgentInvocation:
    executable: str
    arguments: list[str]
    environment: dict[str, str] = field(default_factory=dict)


@dataclass
class AgentLaunchConfig:
    executable: str
    resume_flag: str  # e.g. "-s" for opencode, "--resume" for codex
    no_replay_flag: Optional[str] = None  # only used when caller explicitly requests
    extra_resume_args: list[str] = field(default_factory=list)
    environment: dict[str, str] = field(default_factory=dict)

    def invocation(self, session_id: str, no_replay: bool = False) -> AgentInvocation:
        args = [self.resume_flag, session_id]
        if no_replay and self.no_replay_flag:
            args.append(self.no_replay_flag)
        args += self.extra_resume_args
        return AgentInvocation(
            executable=self.executable,
            arguments=args,
            environment=dict(self.environment),
        )


@dataclass
class AgentSession:
    id: str
    title: str
    directory: str
    time_created: int
    archived: bool = False
    provider_id: str = ""


class AgentProvider(ABC):
    """An AI agent CLI that LianTai can launch and resume."""

    id: str = "base"
    display_name: str = "Base"
    executable_names: tuple[str, ...] = ()

    @abstractmethod
    def launch_config(self) -> AgentLaunchConfig:
        ...

    def is_installed(self) -> bool:
        return self.executable_path() is not None

    def executable_path(self) -> str | None:
        for name in self.executable_names:
            p = which(name)
            if p:
                return p
        return None

    def list_sessions(  # noqa: A003 - shadowing builtin is intentional API name
        self, limit: int = 100, include_archived: bool = False
    ) -> list[AgentSession]:
        return []

    def find_session(self, session_id: str) -> AgentSession | None:
        for s in self.list_sessions(limit=1000, include_archived=True):
            if s.id == session_id:
                return s
        return None

    def resume_command(self, session_id: str, no_replay: bool = False) -> str:
        inv = self.launch_config().invocation(session_id, no_replay=no_replay)
        return " ".join([inv.executable, *inv.arguments])


__all__ = ["AgentInvocation", "AgentLaunchConfig", "AgentSession", "AgentProvider"]
