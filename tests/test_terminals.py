"""Tests for terminal launcher backends and runner script generation."""

from __future__ import annotations

import os

import pytest

from liantai.core.models import OS, Geometry, LaunchRequest, PythonEnv, ShellType
from liantai.core.terminals import all_launchers, pick
from liantai.core.terminals.windows import (
    CmdLauncher,
    ConEmuLauncher,
    TabbyLauncher,
    WindowsTerminalLauncher,
    _write_runner_script,
)


def test_all_launchers_cover_current_os():
    launchers = list(all_launchers())
    assert len(launchers) >= 1
    ids = {t.id for t in launchers}
    # On Windows we expect at least wt and cmd.
    if os.name == "nt":
        assert {"wt", "cmd"} <= ids


def test_pick_returns_available_first():
    launcher = pick()
    if launcher is None:
        pytest.skip("no launcher on this OS")
    assert launcher.is_available()


def test_pick_specific_id():
    if os.name != "nt":
        pytest.skip("windows-only check")
    assert pick("cmd").id == "cmd"
    assert pick("wt").id == "wt"
    assert pick("nonexistent") is None


def test_write_runner_script_powershell(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP", str(tmp_path))
    req = LaunchRequest(commands=['echo "hi"'], hold=True)
    path, ext = _write_runner_script(req, ShellType.POWERSHELL)
    assert ext == ".ps1"
    content = open(path, encoding="utf-8").read()
    assert 'echo "hi"' in content
    assert "Read-Host" in content  # hold prompt


def test_write_runner_script_cmd(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP", str(tmp_path))
    req = LaunchRequest(commands=["echo hi"], hold=True)
    path, ext = _write_runner_script(req, ShellType.CMD)
    assert ext == ".bat"
    content = open(path, encoding="utf-8").read()
    assert "echo hi" in content
    assert "pause" in content


def test_write_runner_script_bash(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP", str(tmp_path))
    req = LaunchRequest(commands=["echo hi"], hold=True)
    path, ext = _write_runner_script(req, ShellType.UNIX)
    assert ext == ".sh"
    content = open(path, encoding="utf-8").read()
    assert "echo hi" in content
    assert "read -r" in content


def test_write_runner_no_hold(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP", str(tmp_path))
    req = LaunchRequest(commands=["echo hi"], hold=False)
    path, _ = _write_runner_script(req, ShellType.POWERSHELL)
    content = open(path, encoding="utf-8").read()
    assert "Read-Host" not in content


def test_wt_launcher_spawn_writes_runner(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP", str(tmp_path))
    if os.name != "nt":
        pytest.skip("windows-only")
    launcher = WindowsTerminalLauncher()
    if not launcher.is_available():
        pytest.skip("wt not installed")
    # Simulate what core.launch() would do: prepend the conda activation
    # commands for the requested env before the user command.
    env = PythonEnv(
        name="dev",
        kind="conda",
        path="C:\\Miniconda3\\envs\\dev",
        python="C:\\Miniconda3\\envs\\dev\\python.exe",
    )
    from liantai.core.envs.conda import CondaEnvProvider

    act = CondaEnvProvider().activation(env, ShellType.POWERSHELL, OS.WINDOWS)
    commands = list(act.commands) + ["opencode -s ses_x"]
    req = LaunchRequest(
        env=env,
        commands=commands,
        title="LianTai test",
        geometry=Geometry(100, 100, 1200, 800),
        terminal="wt",
        hold=False,
    )
    path, _ = _write_runner_script(req, ShellType.POWERSHELL)
    content = open(path, encoding="utf-8").read()
    assert "conda-hook.ps1" in content
    assert "conda activate" in content
    assert "opencode -s ses_x" in content
    assert "Read-Host" not in content  # hold=False


def test_tabby_launcher_is_available_on_this_machine():
    if os.name != "nt":
        pytest.skip("windows-only")
    launcher = TabbyLauncher()
    # On the dev machine Tabby is installed under LOCALAPPDATA.
    assert launcher.is_available() is True


def test_conemu_launcher_not_available_by_default():
    if os.name != "nt":
        pytest.skip("windows-only")
    assert ConEmuLauncher().is_available() is False


def test_cmd_launcher_always_available():
    if os.name != "nt":
        pytest.skip("windows-only")
    assert CmdLauncher().is_available() is True
