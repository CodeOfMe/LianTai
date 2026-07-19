"""Base classes for environment providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..models import OS, PythonEnv, ShellType


@dataclass
class ActivationScript:
    """A shell-specific activation snippet for one environment.

    `commands` is a list of shell commands to run before any user command.
    """

    shell: ShellType
    commands: list[str]


class EnvironmentProvider(ABC):
    """Discovers Python environments and produces activation snippets."""

    name: str = "base"

    @abstractmethod
    def list(self) -> list[PythonEnv]:
        """Return all environments known to this provider."""

    @abstractmethod
    def find(self, name: str) -> PythonEnv | None:
        """Return the named environment, or None."""

    def activation(self, env: PythonEnv, shell: ShellType, os_: OS) -> ActivationScript:
        """Return shell-specific commands to activate `env`. Override per provider."""
        return ActivationScript(shell=shell, commands=[])


__all__ = ["EnvironmentProvider", "ActivationScript"]
