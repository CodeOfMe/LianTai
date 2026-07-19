"""Core data models for LianTai."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class OS(str, Enum):
    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"


class ShellType(str, Enum):
    UNIX = "unix"
    POWERSHELL = "powershell"
    CMD = "cmd"


@dataclass
class PythonEnv:
    """A resolvable Python environment (conda, venv, or system)."""

    name: str
    kind: str  # "conda" | "venv" | "system"
    path: str  # env root (conda env dir, venv dir, or "")
    python: str  # absolute path to python executable
    is_active: bool = False


@dataclass
class Geometry:
    """Window geometry (all values in pixels). None means 'leave to OS'."""

    x: int | None = None
    y: int | None = None
    width: int | None = None
    height: int | None = None

    def any(self) -> bool:
        return any(v is not None for v in (self.x, self.y, self.width, self.height))


@dataclass
class LaunchRequest:
    """Everything LianTai needs to spawn one terminal window/tab."""

    env: PythonEnv | None = None
    cwd: str | None = None
    commands: list[str] = field(default_factory=list)
    title: str | None = None
    geometry: Geometry = field(default_factory=Geometry)
    terminal: str | None = None  # explicit terminal id; None = auto-detect
    shell: str | None = None  # preferred shell inside terminal
    opencode_session: str | None = None
    hold: bool = True  # keep terminal open after commands finish
