"""Linux terminal launchers: gnome-terminal, konsole, xterm, alacritty, kitty."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Iterable

from ..models import OS, LaunchRequest
from ..platform import which
from .base import SpawnResult, TerminalLauncher


def _write_runner_script(request: LaunchRequest) -> str:
    runner = os.path.join(os.environ.get("TMPDIR", "/tmp"), "liantai_runner.sh")
    body = "\n".join(request.commands)
    if request.hold:
        body += '\nread -r -p "Press Enter to close " _'
    script = f"#!/usr/bin/env bash\n# LianTai runner\nset -e\n{body}\n"
    with open(runner, "w", encoding="utf-8") as f:
        f.write(script)
    os.chmod(runner, 0o755)
    return runner


class _PosixLauncher(TerminalLauncher):
    os_ = OS.LINUX
    binary: str = ""

    def is_available(self) -> bool:
        return which(self.binary) is not None


class GnomeTerminalLauncher(_PosixLauncher):
    id = "gnome-terminal"
    name = "GNOME Terminal"
    binary = "gnome-terminal"

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        args = [self.binary]
        if request.title:
            args += ["--title", request.title]
        args += ["--", "bash", runner]
        if request.cwd:
            args = [self.binary, "--working-directory", request.cwd, "--", "bash", runner]
        proc = subprocess.Popen(args, cwd=request.cwd, close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class KonsoleLauncher(_PosixLauncher):
    id = "konsole"
    name = "Konsole"
    binary = "konsole"

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        args = [self.binary, "-e", "bash", runner]
        if request.cwd:
            args = [self.binary, "--workdir", request.cwd, "-e", "bash", runner]
        proc = subprocess.Popen(args, cwd=request.cwd, close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class XtermLauncher(_PosixLauncher):
    id = "xterm"
    name = "xterm"
    binary = "xterm"

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        args = [self.binary, "-e", "bash", runner]
        if request.title:
            args = [self.binary, "-T", request.title, "-e", "bash", runner]
        proc = subprocess.Popen(args, cwd=request.cwd, close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class AlacrittyLauncher(_PosixLauncher):
    id = "alacritty"
    name = "Alacritty"
    binary = "alacritty"

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        args = [self.binary, "-e", "bash", runner]
        if request.cwd:
            args = [self.binary, "--working-directory", request.cwd, "-e", "bash", runner]
        proc = subprocess.Popen(args, cwd=request.cwd, close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class KittyLauncher(_PosixLauncher):
    id = "kitty"
    name = "Kitty"
    binary = "kitty"

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        args = [self.binary, "--", "bash", runner]
        if request.cwd:
            args = [self.binary, "--directory", request.cwd, "--", "bash", runner]
        proc = subprocess.Popen(args, cwd=request.cwd, close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


def launchers() -> Iterable[TerminalLauncher]:
    return [
        GnomeTerminalLauncher(),
        KonsoleLauncher(),
        KittyLauncher(),
        AlacrittyLauncher(),
        XtermLauncher(),
    ]


__all__ = [
    "GnomeTerminalLauncher",
    "KonsoleLauncher",
    "XtermLauncher",
    "AlacrittyLauncher",
    "KittyLauncher",
    "launchers",
]
