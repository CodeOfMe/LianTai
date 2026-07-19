"""Terminal launchers (Windows / macOS / Linux)."""

from __future__ import annotations

from . import linux as _linux  # noqa: F401
from . import macos as _macos  # noqa: F401
from . import windows as _windows  # noqa: F401
from .base import TerminalLauncher


def all_launchers():
    from ..platform import current_os
    from . import linux, macos, windows

    os_ = current_os()
    if os_.value == "windows":
        return windows.launchers()
    if os_.value == "macos":
        return macos.launchers()
    return linux.launchers()


def pick(terminal_id: str | None = None) -> TerminalLauncher | None:
    """Return the best available launcher, or the one matching `terminal_id`."""
    available = [t for t in all_launchers() if t.is_available()]
    if not available:
        return None
    if terminal_id:
        for t in available:
            if t.id == terminal_id:
                return t
        return None
    return available[0]


__all__ = ["TerminalLauncher", "all_launchers", "pick"]
