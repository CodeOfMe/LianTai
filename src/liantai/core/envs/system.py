"""System Python provider (no activation needed)."""

from __future__ import annotations

import os
import sys

from ..models import PythonEnv
from .base import EnvironmentProvider


class SystemPythonProvider(EnvironmentProvider):
    name = "system"

    def list(self) -> list[PythonEnv]:
        return [
            PythonEnv(
                name="system",
                kind="system",
                path="",
                python=sys.executable,
                is_active=True,
            )
        ]

    def find(self, name: str) -> PythonEnv | None:
        if name in ("system", "sys", "python"):
            return self.list()[0]
        if os.path.isfile(name):
            return PythonEnv(name="system", kind="system", path="", python=name)
        return None


__all__ = ["SystemPythonProvider"]
