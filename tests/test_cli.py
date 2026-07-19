"""Tests for CLI argument parsing and subcommand routing."""

from __future__ import annotations

import argparse

import pytest

from liantai.cli import _parse_geometry, build_parser, main
from liantai.core.models import Geometry


def test_parse_geometry_full():
    g = _parse_geometry("100,200,1200,800")
    assert g == Geometry(100, 200, 1200, 800)


def test_parse_geometry_with_dashes_for_omitted():
    g = _parse_geometry("100,100,-,-")
    assert g.x == 100 and g.y == 100 and g.width is None and g.height is None


def test_parse_geometry_too_many_parts():
    with pytest.raises(argparse.ArgumentTypeError):
        _parse_geometry("1,2,3,4,5")


def test_parse_geometry_invalid_part():
    with pytest.raises(argparse.ArgumentTypeError):
        _parse_geometry("1,abc,3,4")


def test_build_parser_has_subcommands():
    parser = build_parser()
    {a for a in dir(parser)}
    # Subparsers registered via dest="command"
    args = parser.parse_args(["sessions"])
    assert args.command == "sessions"
    args = parser.parse_args(["envs"])
    assert args.command == "envs"
    args = parser.parse_args(["terminals"])
    assert args.command == "terminals"
    args = parser.parse_args(["agents"])
    assert args.command == "agents"
    args = parser.parse_args(["agent-sessions", "--agent", "opencode"])
    assert args.command == "agent-sessions" and args.agent == "opencode"


def test_main_terminals_runs():
    rc = main(["terminals"])
    assert rc in (0, 1)  # 1 when no terminal found (unlikely on dev)


def test_main_envs_runs():
    rc = main(["envs"])
    assert rc == 0


def test_main_agents_runs():
    rc = main(["agents"])
    assert rc in (0, 1)


def test_main_where_runs():
    rc = main(["where"])
    assert rc == 0


def test_main_sessions_runs():
    rc = main(["sessions", "-n", "3"])
    assert rc in (0, 1)


def test_main_agent_sessions_unknown_agent():
    rc = main(["agent-sessions", "--agent", "nope"])
    assert rc == 2


def test_main_launch_unknown_env_returns_2():
    # Combine --env with --opencode so the targeted-launch path is taken
    # (without a session-specific flag, `liantai --env xxx` would trigger
    # the all-sessions default behavior and never validate the env name).
    rc = main(["--env", "definitely-not-real-env-xyz", "--opencode", "ses_fake"])
    assert rc == 2


def test_main_launch_unknown_agent_returns_2():
    rc = main(["--agent", "nope", "--session", "x"])
    assert rc == 2


def test_main_version_exits_zero(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["-V"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "liantai" in out


def test_main_no_args_invokes_all_sessions(monkeypatch):
    """Bare `liantai` should call cmd_all_sessions, not cmd_launch."""
    called = {"all": False}

    def fake_all(args, cfg):
        called["all"] = True
        return 0

    monkeypatch.setattr("liantai.cli.cmd_all_sessions", fake_all)
    rc = main([])
    assert rc == 0
    assert called["all"] is True


def test_main_all_sessions_flag_invokes_all_sessions(monkeypatch):
    called = {"all": False}

    def fake_all(args, cfg):
        called["all"] = True
        return 0

    monkeypatch.setattr("liantai.cli.cmd_all_sessions", fake_all)
    rc = main(["--all-sessions", "-n", "5"])
    assert rc == 0
    assert called["all"] is True


def test_main_opencode_flag_does_not_trigger_all_sessions(monkeypatch):
    called = {"all": False}

    def fake_all(args, cfg):
        called["all"] = True
        return 0

    monkeypatch.setattr("liantai.cli.cmd_all_sessions", fake_all)
    # --opencode with a fake session will fail with rc=2 (session not found),
    # but importantly should NOT have called cmd_all_sessions.
    rc = main(["--opencode", "ses_fake_xyz"])
    assert called["all"] is False
    assert rc == 2
