"""Platform detection helpers."""

from __future__ import annotations

import os
import sys

from .models import OS


def current_os() -> OS:
    if sys.platform.startswith("win"):
        return OS.WINDOWS
    if sys.platform == "darwin":
        return OS.MACOS
    return OS.LINUX


def which(name: str) -> str | None:
    """Cross-platform PATH lookup that also respects PATHEXT on Windows."""

    from shutil import which as _which

    return _which(name)


def conda_root() -> str | None:
    """Best-effort discovery of the conda installation root."""

    for env_var in ("CONDA_ROOT", "CONDA_PREFIX", "MAMBA_ROOT_PREFIX"):
        v = os.environ.get(env_var)
        if v:
            root = os.path.dirname(v) if env_var == "CONDA_PREFIX" else v
            if os.path.isfile(os.path.join(root, "Scripts", "activate.bat")) or os.path.isfile(
                os.path.join(root, "bin", "activate")
            ):
                return root
    for candidate in (
        r"C:\Miniconda3",
        r"C:\ProgramData\Miniconda3",
        r"C:\Anaconda3",
        os.path.expanduser("~/miniconda3"),
        os.path.expanduser("~/anaconda3"),
        "/opt/conda",
    ):
        if os.path.isdir(candidate):
            return candidate
    return None
