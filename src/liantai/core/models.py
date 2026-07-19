"""Core data models for LianTai."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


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

    env: Optional[PythonEnv] = None
    cwd: Optional[str] = None
    commands: list[str] = field(default_factory=list)
    title: Optional[str] = None
    geometry: Geometry = field(default_factory=Geometry)
    terminal: Optional[str] = None  # explicit terminal id; None = auto-detect
    shell: Optional[str] = None  # preferred shell inside terminal
    opencode_session: Optional[str] = None  # shorthand for agent_id="opencode"
    agent_id: Optional[str] = None  # opencode | codex | claude | cursor | gemini | ...
    agent_session: Optional[str] = None
    no_replay: bool = False
    hold: bool = True  # keep terminal open after commands finish
