"""Conda environment provider."""

from __future__ import annotations

import json
import os
import subprocess

from ..models import OS, PythonEnv, ShellType
from ..platform import conda_root
from .base import ActivationScript, EnvironmentProvider


def _conda_exec() -> str | None:
    # Prefer `conda` on PATH; fall back to conda_root/Scripts/conda (Windows)
    # or conda_root/bin/conda (Unix).
    from shutil import which

    conda = which("conda")
    if conda:
        return conda
    root = conda_root()
    if not root:
        return None
    if os.name == "nt":
        candidate = os.path.join(root, "Scripts", "conda.exe")
        return candidate if os.path.isfile(candidate) else None
    candidate = os.path.join(root, "bin", "conda")
    return candidate if os.path.isfile(candidate) else None


def _conda_run(*args: str) -> str | None:
    exe = _conda_exec()
    if not exe:
        return None
    try:
        proc = subprocess.run(
            [exe, *args, "--json"],
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


class CondaEnvProvider(EnvironmentProvider):
    name = "conda"

    def list(self) -> list[PythonEnv]:
        raw = _conda_run("env", "list")
        if not raw:
            return []
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return []
        envs: list[PythonEnv] = []
        active_prefix = os.environ.get("CONDA_PREFIX")
        for entry in data.get("envs", []):
            name = os.path.basename(entry)
            # Conda encodes the base env as the root dir basename ("miniconda3", etc.)
            if os.path.normpath(entry) == os.path.normpath(conda_root() or ""):
                name = "base"
            python = self._python_exe(entry)
            if not python:
                continue
            envs.append(
                PythonEnv(
                    name=name,
                    kind="conda",
                    path=entry,
                    python=python,
                    is_active=active_prefix is not None
                    and os.path.normpath(entry) == os.path.normpath(active_prefix),
                )
            )
        return envs

    def find(self, name: str) -> PythonEnv | None:
        for env in self.list():
            if env.name == name or os.path.basename(env.path) == name:
                return env
        return None

    def activation(self, env: PythonEnv, shell: ShellType, os_: OS) -> ActivationScript:
        root = conda_root() or os.path.dirname(env.path)
        if os_ == OS.WINDOWS:
            if shell == ShellType.CMD:
                cmds = [f'call "{root}\\Scripts\\activate.bat" "{env.path}"']
            elif shell == ShellType.POWERSHELL:
                cmds = [
                    f'& "{root}\\shell\\condabin\\conda-hook.ps1"',
                    f'conda activate "{env.name}"',
                ]
            else:  # git-bash / unix shell on Windows
                cmds = [
                    f'. "{root}/etc/profile.d/conda.sh"',
                    f'conda activate "{env.name}"',
                ]
        else:
            cmds = [
                f'. "{root}/etc/profile.d/conda.sh"',
                f'conda activate "{env.name}"',
            ]
        return ActivationScript(shell=shell, commands=cmds)

    @staticmethod
    def _python_exe(env_path: str) -> str | None:
        if os.name == "nt":
            exe = os.path.join(env_path, "python.exe")
        else:
            exe = os.path.join(env_path, "bin", "python")
        return exe if os.path.isfile(exe) else None


__all__ = ["CondaEnvProvider"]
