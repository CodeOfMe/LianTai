"""Base classes for terminal launchers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..models import OS, LaunchRequest, ShellType


@dataclass
class SpawnResult:
    launcher_id: str
    pid: int | None = None
    extra: dict = None  # type: ignore[assignment]


class TerminalLauncher(ABC):
    """A backend that can open a new terminal window/tab."""

    id: str = "base"
    name: str = "Base"
    os_: OS  # set by subclass

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if this launcher's binary exists on the current system."""

    @abstractmethod
    def spawn(self, request: LaunchRequest) -> SpawnResult:
        """Open a new terminal and run the prepared command script."""

    # ----- helpers shared by backends -----

    @staticmethod
    def default_shell(os_: OS) -> ShellType:
        if os_ == OS.WINDOWS:
            return ShellType.POWERSHELL
        return ShellType.UNIX


__all__ = ["TerminalLauncher", "SpawnResult"]
