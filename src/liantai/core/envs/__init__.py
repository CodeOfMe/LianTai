"""Environment providers (conda / venv / system)."""

from __future__ import annotations

from .base import ActivationScript, EnvironmentProvider
from .conda import CondaEnvProvider
from .system import SystemPythonProvider
from .venv import VenvProvider


def default_providers() -> list[EnvironmentProvider]:
    return [CondaEnvProvider(), VenvProvider(), SystemPythonProvider()]


__all__ = [
    "EnvironmentProvider",
    "ActivationScript",
    "CondaEnvProvider",
    "VenvProvider",
    "SystemPythonProvider",
    "default_providers",
]
