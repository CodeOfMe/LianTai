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

    def spawn_many(self, requests: list[LaunchRequest]) -> SpawnResult:
        """Open one window with multiple tabs (one per request).

        Default implementation simply loops `spawn` for backends that do not
        support a single multi-tab invocation. Backends like Windows Terminal
        or macOS Terminal.app override this to open all tabs in one window."""
        last: SpawnResult | None = None
        for req in requests:
            last = self.spawn(req)
        return last or SpawnResult(launcher_id=self.id)

    # ----- helpers shared by backends -----

    @staticmethod
    def default_shell(os_: OS) -> ShellType:
        if os_ == OS.WINDOWS:
            return ShellType.POWERSHELL
        return ShellType.UNIX


__all__ = ["TerminalLauncher", "SpawnResult"]
