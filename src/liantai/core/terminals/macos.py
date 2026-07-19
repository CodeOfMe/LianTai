"""macOS terminal launchers: Terminal.app and iTerm2."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Iterable

from ..models import OS, LaunchRequest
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


class TerminalAppLauncher(TerminalLauncher):
    id = "terminal-app"
    name = "Terminal.app"
    os_ = OS.MACOS

    def is_available(self) -> bool:
        return os.path.exists("/Applications/Utilities/Terminal.app")

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        script = f'tell application "Terminal"\nactivate\ndo script "{runner}"\nend tell'
        if request.title:
            script += f'\nset custom title of front window to "{request.title}"'
        subprocess.Popen(["osascript", "-e", script], close_fds=True)
        return SpawnResult(launcher_id=self.id)


class ITerm2Launcher(TerminalLauncher):
    id = "iterm2"
    name = "iTerm2"
    os_ = OS.MACOS

    def is_available(self) -> bool:
        return os.path.exists("/Applications/iTerm.app")

    def spawn(self, request: LaunchRequest) -> SpawnResult:
        runner = _write_runner_script(request)
        script = f'''
tell application "iTerm"
    activate
    set newWindow to (create window with default profile)
    tell current session of newWindow
        write text "{runner}"
    end tell
end tell
'''
        subprocess.Popen(["osascript", "-e", script], close_fds=True)
        return SpawnResult(launcher_id=self.id)


def launchers() -> Iterable[TerminalLauncher]:
    return [ITerm2Launcher(), TerminalAppLauncher()]


__all__ = ["TerminalAppLauncher", "ITerm2Launcher", "launchers"]
