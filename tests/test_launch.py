"""Integration test: core.launch() injects env activation + agent resume command."""

from __future__ import annotations

import os

import pytest

from liantai.core import Geometry, LaunchRequest, launch
from liantai.core.models import PythonEnv


def test_launch_builds_full_command_chain(tmp_path, monkeypatch):
    """Verify launch() produces a runner with conda activation + opencode resume."""
    monkeypatch.setenv("TEMP", str(tmp_path))
    if os.name != "nt":
        pytest.skip("windows-only")

    captured = {}

    class FakeLauncher:
        id = "fake"
        name = "Fake"
        os_ = None

        def is_available(self):
            return True

        def spawn(self, request):
            captured["commands"] = list(request.commands)
            captured["terminal"] = request.terminal
            from liantai.core.terminals.base import SpawnResult

            return SpawnResult(launcher_id=self.id, pid=42)

    monkeypatch.setattr("liantai.core.pick", lambda terminal_id=None: FakeLauncher())
    monkeypatch.setattr("liantai.core.move_active_window", lambda g, **kw: True)

    env = PythonEnv(
        name="dev",
        kind="conda",
        path="C:\\Miniconda3\\envs\\dev",
        python="C:\\Miniconda3\\envs\\dev\\python.exe",
    )
    req = LaunchRequest(
        env=env,
        agent_id="opencode",
        agent_session="ses_test",
        terminal="fake",
        geometry=Geometry(0, 0, 100, 100),
        hold=False,
    )
    pid = launch(req)
    assert pid == 42
    cmds = captured["commands"]
    joined = " ".join(cmds)
    assert "conda-hook.ps1" in joined or "activate.bat" in joined or "conda.sh" in joined
    assert "conda activate" in joined
    assert "opencode -s ses_test" in joined
    assert "--no-replay" not in joined  # default no_replay=False


def test_launch_with_no_replay_adds_mini(monkeypatch, tmp_path):
    monkeypatch.setenv("TEMP", str(tmp_path))
    if os.name != "nt":
        pytest.skip("windows-only")

    captured = {}

    class FakeLauncher:
        id = "fake"
        name = "Fake"
        os_ = None

        def is_available(self):
            return True

        def spawn(self, request):
            captured["commands"] = list(request.commands)
            from liantai.core.terminals.base import SpawnResult

            return SpawnResult(launcher_id=self.id, pid=1)

    monkeypatch.setattr("liantai.core.pick", lambda terminal_id=None: FakeLauncher())
    monkeypatch.setattr("liantai.core.move_active_window", lambda g, **kw: True)

    req = LaunchRequest(
        agent_id="opencode",
        agent_session="ses_x",
        no_replay=True,
        terminal="fake",
        hold=False,
    )
    launch(req)
    joined = " ".join(captured["commands"])
    assert "--mini" in joined and "--no-replay" in joined
