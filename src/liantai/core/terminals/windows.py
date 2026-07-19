"""Windows terminal launchers: Windows Terminal, Tabby, ConEmu, plain cmd."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Iterable

from ..models import OS, LaunchRequest, ShellType
from ..platform import which
from .base import SpawnResult, TerminalLauncher


def _quote(s: str) -> str:
    return '"' + s.replace('"', '\\"') + '"'


def _write_runner_script(request: LaunchRequest, shell: ShellType) -> tuple[str, str]:
    """Write a small runner script that activates env + runs commands, returning
    (path, extension). The script stays open after commands finish when
    request.hold is True."""

    commands = list(request.commands)
    ext = ".ps1" if shell == ShellType.POWERSHELL else (".bat" if shell == ShellType.CMD else ".sh")
    runner_dir = os.environ.get("TEMP", os.getcwd())
    path = os.path.join(runner_dir, f"liantai_runner{ext}")
    if shell == ShellType.POWERSHELL:
        body = "\n".join(commands + ([""] if not request.hold else []))
        if request.hold:
            body += "\nWrite-Host '' ; Read-Host 'Press Enter to close' | Out-Null"
        script = f"# LianTai runner\n$ErrorActionPreference = 'Stop'\n{body}\n"
    elif shell == ShellType.CMD:
        body = "\r\n".join(commands)
        if request.hold:
            body += "\r\npause"
        script = f"@echo off\r\nREM LianTai runner\r\n{body}\r\n"
    else:  # bash / sh
        body = "\n".join(commands)
        if request.hold:
            body += "\nread -r -p 'Press Enter to close ' _"
        script = f"#!/usr/bin/env bash\n# LianTai runner\nset -e\n{body}\n"
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(script)
    return path, ext


class WindowsTerminalLauncher(TerminalLauncher):
    id = "wt"
    name = "Windows Terminal"
    os_ = OS.WINDOWS

    def is_available(self) -> bool:
        return which("wt.exe") is not None

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        shell = ShellType.POWERSHELL  # wt default
        runner, _ = _write_runner_script(request, shell)
        # Build: wt.exe --title <title> -d <cwd> powershell -NoExit -NoProfile -File <runner>
        args = []
        if request.title:
            args += ["--title", request.title]
        else:
            args += ["--title", "LianTai"]
        if request.cwd:
            args += ["-d", request.cwd]
        # `-NoProfile` avoids the slow PS profile load; the runner script sets
        # $host.UI.RawUI.WindowTitle for any title changes after launch.
        args += ["powershell", "-NoExit", "-NoProfile", "-File", runner]
        proc = subprocess.Popen(["wt.exe", *args], close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class TabbyLauncher(TerminalLauncher):
    id = "tabby"
    name = "Tabby"
    os_ = OS.WINDOWS

    def is_available(self) -> bool:
        if which("Tabby.exe") is not None:
            return True
        # Common install locations not on PATH.
        for env_var in ("LOCALAPPDATA", "ProgramFiles"):
            base = os.environ.get(env_var)
            if not base:
                continue
            cand = os.path.join(base, "Programs", "tabby", "Tabby.exe") if env_var == "LOCALAPPDATA" else os.path.join(base, "Tabby", "Tabby.exe")
            if os.path.isfile(cand):
                return True
        return False

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        shell = ShellType.UNIX  # Tabby default profile on this machine is git-bash
        runner, _ = _write_runner_script(request, shell)
        exe = which("Tabby.exe")
        if exe is None:
            base = os.environ.get("LOCALAPPDATA", "")
            exe = os.path.join(base, "Programs", "tabby", "Tabby.exe")
        cmd = f"bash {_quote(runner)}"
        proc = subprocess.Popen([exe, "run", cmd], close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class ConEmuLauncher(TerminalLauncher):
    id = "conemu"
    name = "ConEmu"
    os_ = OS.WINDOWS

    def is_available(self) -> bool:
        return which("ConEmu64.exe") is not None or which("ConEmuC64.exe") is not None

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        shell = ShellType.CMD
        runner, _ = _write_runner_script(request, shell)
        exe = which("ConEmu64.exe") or "ConEmuC64.exe"
        args = [exe, "/cmd", runner]
        if request.cwd:
            args += ["-dir", request.cwd]
        proc = subprocess.Popen(args, close_fds=True)
        return SpawnResult(launcher_id=self.id, pid=proc.pid)


class CmdLauncher(TerminalLauncher):
    """Plain cmd.exe window (always available on Windows)."""

    id = "cmd"
    name = "Command Prompt"
    os_ = OS.WINDOWS

    def is_available(self) -> bool:
        return True

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        shell = ShellType.CMD
        runner, _ = _write_runner_script(request, shell)
        args = ["start", "cmd", "/k", runner]
        if request.cwd:
            subprocess.Popen(args, cwd=request.cwd, shell=True, close_fds=True)
        else:
            subprocess.Popen(args, shell=True, close_fds=True)
        return SpawnResult(launcher_id=self.id)


def launchers() -> Iterable[TerminalLauncher]:
    return [WindowsTerminalLauncher(), TabbyLauncher(), ConEmuLauncher(), CmdLauncher()]


__all__ = [
    "WindowsTerminalLauncher",
    "TabbyLauncher",
    "ConEmuLauncher",
    "CmdLauncher",
    "launchers",
]
