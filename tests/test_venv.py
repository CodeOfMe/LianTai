"""Tests for venv provider: discovery by path, by name, and activation snippets."""

from __future__ import annotations

import os

import pytest

from liantai.core.envs.venv import VenvProvider
from liantai.core.models import OS, ShellType


@pytest.fixture
def fake_venv(tmp_path):
    venv = tmp_path / "myenv"
    (venv).mkdir()
    (venv / "pyvenv.cfg").write_text("home = C:\\Python312\n")
    scripts = venv / "Scripts" if os.name == "nt" else venv / "bin"
    scripts.mkdir()
    exe = scripts / ("python.exe" if os.name == "nt" else "python")
    exe.write_text("")
    return str(venv), "myenv"


def test_venv_find_by_path(fake_venv):
    path, name = fake_venv
    p = VenvProvider()
    env = p.find(path)
    assert env is not None
    assert env.kind == "venv"
    assert env.name == name
    assert os.path.isfile(env.python)


def test_venv_find_by_name_missing(tmp_path):
    p = VenvProvider()
    assert p.find(str(tmp_path / "nope")) is None


def test_venv_find_by_nonexistent_name():
    p = VenvProvider()
    assert p.find("does-not-exist-env-xyz") is None


def test_venv_activation_powershell(fake_venv):
    path, _ = fake_venv
    env = VenvProvider().find(path)
    act = VenvProvider().activation(env, ShellType.POWERSHELL, OS.WINDOWS)
    joined = " ".join(act.commands)
    assert "Activate.ps1" in joined


def test_venv_activation_cmd(fake_venv):
    path, _ = fake_venv
    env = VenvProvider().find(path)
    act = VenvProvider().activation(env, ShellType.CMD, OS.WINDOWS)
    joined = " ".join(act.commands)
    assert "activate.bat" in joined


def test_venv_activation_bash(fake_venv):
    path, _ = fake_venv
    env = VenvProvider().find(path)
    act = VenvProvider().activation(env, ShellType.UNIX, OS.WINDOWS)
    joined = " ".join(act.commands)
    assert "activate" in joined


def test_venv_activation_unix(fake_venv):
    path, _ = fake_venv
    env = VenvProvider().find(path)
    act = VenvProvider().activation(env, ShellType.UNIX, OS.LINUX)
    joined = " ".join(act.commands)
    assert "activate" in joined


def test_venv_list_empty_when_no_active():
    os.environ.pop("VIRTUAL_ENV", None)
    assert VenvProvider().list() == []


def test_venv_list_with_active_env(fake_venv, monkeypatch):
    path, _ = fake_venv
    monkeypatch.setenv("VIRTUAL_ENV", path)
    envs = VenvProvider().list()
    assert len(envs) == 1
    assert envs[0].is_active is True
