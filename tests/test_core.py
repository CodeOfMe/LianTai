"""Tests for LianTai core."""

from __future__ import annotations

import os

from liantai.core import Geometry, current_os, resolve_env
from liantai.core.envs import default_providers
from liantai.core.opencode import list_sessions, resume_command
from liantai.core.terminals import all_launchers, pick


def test_geometry_any():
    assert Geometry().any() is False
    assert Geometry(x=10).any() is True
    assert Geometry(width=800).any() is True


def test_resume_command():
    cmd = resume_command("ses_abc")
    assert "opencode" in cmd and "ses_abc" in cmd
    # Default no_replay=False -> no --no-replay flag
    assert "--no-replay" not in cmd


def test_resume_command_with_no_replay():
    cmd = resume_command("ses_abc", no_replay=True)
    assert "--no-replay" in cmd and "--mini" in cmd


def test_list_sessions_returns_list():
    sessions = list_sessions(limit=5)
    assert isinstance(sessions, list)


def test_default_providers_present():
    names = {p.name for p in default_providers()}
    assert {"conda", "venv", "system"} <= names


def test_pick_returns_launcher():
    launcher = pick()
    # On CI / unknown envs this may be None; on the dev machine there's always cmd.
    if launcher is None:
        return
    assert launcher.id


def test_resolve_env_system():
    env = resolve_env("system")
    assert env is not None and env.kind == "system"


def test_current_os():
    assert current_os().value in {"windows", "macos", "linux"}


def test_all_launchers_is_iterable():
    launchers = list(all_launchers())
    assert len(launchers) >= 1


def test_agent_providers_present():
    from liantai.core.agents import default_providers

    ids = {p.id for p in default_providers()}
    assert {"opencode", "codex", "claude", "cursor", "gemini"} <= ids


def test_opencode_resume_command():
    from liantai.core.agents import get_agent

    agent = get_agent("opencode")
    assert agent is not None
    cmd = agent.resume_command("ses_abc")
    assert "opencode" in cmd and "ses_abc" in cmd
    assert "--no-replay" not in cmd


def test_opencode_resume_with_no_replay():
    from liantai.core.agents import get_agent

    agent = get_agent("opencode")
    cmd = agent.resume_command("ses_abc", no_replay=True)
    assert "--no-replay" in cmd and "--mini" in cmd