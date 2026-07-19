"""Tests for AI agent providers (opencode, codex, claude, cursor, gemini)."""

from __future__ import annotations

from liantai.core.agents import (
    ClaudeProvider,
    CodexProvider,
    CursorProvider,
    GeminiProvider,
    OpencodeProvider,
    default_providers,
    get_agent,
    installed_agents,
)


def test_default_providers_ids():
    ids = {p.id for p in default_providers()}
    assert ids == {"opencode", "codex", "claude", "cursor", "gemini"}


def test_get_agent_known_and_unknown():
    assert get_agent("opencode") is not None
    assert get_agent("codex") is not None
    assert get_agent("nope") is None


def test_opencode_resume_default_no_flags():
    cmd = OpencodeProvider().resume_command("ses_1")
    assert cmd == "opencode -s ses_1"
    assert "--no-replay" not in cmd
    assert "--mini" not in cmd


def test_opencode_resume_with_no_replay_includes_mini():
    cmd = OpencodeProvider().resume_command("ses_1", no_replay=True)
    assert "--mini" in cmd
    assert "--no-replay" in cmd
    # --mini must come before --no-replay (opencode CLI requirement)
    assert cmd.index("--mini") < cmd.index("--no-replay")


def test_codex_resume_command():
    cmd = CodexProvider().resume_command("abc")
    assert cmd == "codex --resume abc"


def test_claude_resume_command():
    cmd = ClaudeProvider().resume_command("abc")
    assert cmd == "claude --resume abc"


def test_cursor_resume_command():
    cmd = CursorProvider().resume_command("abc")
    assert "cursor-agent" in cmd
    assert "--resume abc" in cmd


def test_gemini_resume_command():
    cmd = GeminiProvider().resume_command("abc")
    assert cmd == "gemini --resume abc"


def test_agent_metadata():
    p = OpencodeProvider()
    assert p.id == "opencode"
    assert p.display_name == "opencode"
    assert "opencode" in p.executable_names


def test_installed_agents_returns_list():
    installed = installed_agents()
    assert isinstance(installed, list)
    # On the dev machine at least opencode is installed.
    assert any(p.id == "opencode" for p in installed)


def test_find_session_unknown_returns_none():
    p = OpencodeProvider()
    assert p.find_session("definitely-not-a-real-session-id") is None


def test_agent_launch_config_invocation():
    p = CodexProvider()
    cfg = p.launch_config()
    inv = cfg.invocation("abc")
    assert inv.executable == "codex"
    assert "--resume" in inv.arguments
    assert "abc" in inv.arguments
