"""Tests for conda environment provider activation snippets."""

from __future__ import annotations

import os

from liantai.core.envs.conda import CondaEnvProvider
from liantai.core.models import OS, PythonEnv, ShellType


def _make_env(name="dev", path="C:\\Miniconda3\\envs\\dev"):
    return PythonEnv(name=name, kind="conda", path=path, python=os.path.join(path, "python.exe"))


def test_conda_activation_powershell_windows():
    p = CondaEnvProvider()
    env = _make_env()
    act = p.activation(env, ShellType.POWERSHELL, OS.WINDOWS)
    assert act.shell == ShellType.POWERSHELL
    joined = " ".join(act.commands)
    assert "conda-hook.ps1" in joined
    assert 'conda activate "dev"' in joined


def test_conda_activation_cmd_windows():
    p = CondaEnvProvider()
    env = _make_env()
    act = p.activation(env, ShellType.CMD, OS.WINDOWS)
    joined = " ".join(act.commands)
    assert "activate.bat" in joined
    assert env.path in joined


def test_conda_activation_bash_windows():
    p = CondaEnvProvider()
    env = _make_env()
    act = p.activation(env, ShellType.UNIX, OS.WINDOWS)
    joined = " ".join(act.commands)
    assert "conda.sh" in joined
    assert 'conda activate "dev"' in joined


def test_conda_activation_unix():
    p = CondaEnvProvider()
    env = _make_env(name="dev", path="/opt/conda/envs/dev")
    act = p.activation(env, ShellType.UNIX, OS.LINUX)
    joined = " ".join(act.commands)
    assert "conda.sh" in joined
    assert 'conda activate "dev"' in joined


def test_conda_activation_macos():
    p = CondaEnvProvider()
    env = _make_env(name="dev", path="/Users/x/miniconda3/envs/dev")
    act = p.activation(env, ShellType.UNIX, OS.MACOS)
    joined = " ".join(act.commands)
    assert "conda.sh" in joined


def test_conda_provider_metadata():
    p = CondaEnvProvider()
    assert p.name == "conda"
    envs = p.list()
    assert isinstance(envs, list)
