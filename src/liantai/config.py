"""Optional TOML config (~/.config/liantai/config.toml).

Only used to persist preferred terminal, default conda env, and window
geometry presets. Falls back gracefully when no file exists.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

try:
    import tomllib  # Python 3.11+
    TOMLLIB_AVAILABLE = True
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None
    TOMLLIB_AVAILABLE = False


@dataclass
class Config:
    default_terminal: str | None = None
    default_env: str | None = None
    default_shell: str | None = None
    default_cwd: str | None = None
    default_geometry: dict = field(default_factory=dict)
    hold: bool = True

    @classmethod
    def load(cls) -> Config:
        path = cls.path()
        if not path or not os.path.isfile(path) or not TOMLLIB_AVAILABLE:
            return cls()
        try:
            with open(path, "rb") as f:
                data = tomllib.load(f)
        except Exception:
            return cls()
        return cls(
            default_terminal=data.get("terminal"),
            default_env=data.get("env"),
            default_shell=data.get("shell"),
            default_cwd=data.get("cwd"),
            default_geometry=data.get("geometry", {}) or {},
            hold=bool(data.get("hold", True)),
        )

    @staticmethod
    def path() -> str | None:
        home = os.path.expanduser("~")
        candidates = [
            os.path.join(home, ".config", "liantai", "config.toml"),
            os.path.join(home, ".liantai.toml"),
        ]
        for c in candidates:
            if os.path.isfile(c):
                return c
        return candidates[0]


__all__ = ["Config"]
