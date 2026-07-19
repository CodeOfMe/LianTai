"""Agent providers registry.

Inspired by muxy's `AIProviderRegistry` (Muxy/Services/AI/AIProviderIntegration.swift):
a single list of agent CLIs (opencode, codex, claude, cursor, gemini, ...),
each describing its executable name, resume flag, and (optionally) how to
enumerate its sessions.
"""

from __future__ import annotations

from .base import AgentInvocation, AgentLaunchConfig, AgentProvider, AgentSession
from .claude import ClaudeProvider
from .codex import CodexProvider
from .cursor import CursorProvider
from .gemini import GeminiProvider
from .opencode import OpencodeProvider


def default_providers() -> list[AgentProvider]:
    return [
        OpencodeProvider(),
        CodexProvider(),
        ClaudeProvider(),
        CursorProvider(),
        GeminiProvider(),
    ]


def get(provider_id: str) -> AgentProvider | None:
    for p in default_providers():
        if p.id == provider_id:
            return p
    return None


get_agent = get


def installed() -> list[AgentProvider]:
    return [p for p in default_providers() if p.is_installed()]


installed_agents = installed


__all__ = [
    "AgentInvocation",
    "AgentLaunchConfig",
    "AgentSession",
    "AgentProvider",
    "OpencodeProvider",
    "CodexProvider",
    "ClaudeProvider",
    "CursorProvider",
    "GeminiProvider",
    "default_providers",
    "get",
    "get_agent",
    "installed",
    "installed_agents",
]
