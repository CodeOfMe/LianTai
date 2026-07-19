"""Python venv provider."""

from __future__ import annotations

import os

from ..models import OS, PythonEnv, ShellType
from .base import ActivationScript, EnvironmentProvider


class VenvProvider(EnvironmentProvider):
    """Discovers virtualenv-style environments.

    Looks for a pyvenv.cfg next to a python binary. The provider does not scan
    the whole disk; it only resolves venvs the user passes by path or that are
    referenced via the VIRTUAL_ENV environment variable.
    """

    name = "venv"

    def list(self) -> list[PythonEnv]:
        active = os.environ.get("VIRTUAL_ENV")
        if active and self._is_venv(active):
            env = self._from_path(active)
            if env:
                env.is_active = True
                return [env]
        return []

    def find(self, name: str) -> PythonEnv | None:
        # `name` can be a path or the basename of a path under ~/.venvs
        candidates: list[str] = []
        if os.path.isdir(name) and self._is_venv(name):
            candidates.append(os.path.abspath(name))
        else:
            home_venvs = os.path.expanduser("~/.venvs")
            for parent in (home_venvs, os.path.expanduser("~/.virtualenvs")):
                candidate = os.path.join(parent, name)
                if self._is_venv(candidate):
                    candidates.append(candidate)
        for c in candidates:
            env = self._from_path(c)
            if env:
                return env
        return None

    def activation(self, env: PythonEnv, shell: ShellType, os_: OS) -> ActivationScript:
        if os_ == OS.WINDOWS:
            if shell == ShellType.CMD:
                cmds = [f'call "{env.path}\\Scripts\\activate.bat"']
            elif shell == ShellType.POWERSHELL:
                cmds = [f'& "{env.path}\\Scripts\\Activate.ps1"']
            else:
                cmds = [f'. "{env.path}/Scripts/activate"']
        else:
            cmds = [f'. "{env.path}/bin/activate"']
        return ActivationScript(shell=shell, commands=cmds)

    @staticmethod
    def _is_venv(path: str) -> bool:
        return os.path.isfile(os.path.join(path, "pyvenv.cfg"))

    @staticmethod
    def _from_path(path: str) -> PythonEnv | None:
        if os.name == "nt":
            python = os.path.join(path, "Scripts", "python.exe")
        else:
            python = os.path.join(path, "bin", "python")
        if not os.path.isfile(python):
            return None
        return PythonEnv(
            name=os.path.basename(os.path.normpath(path)),
            kind="venv",
            path=os.path.abspath(path),
            python=python,
        )


__all__ = ["VenvProvider"]
