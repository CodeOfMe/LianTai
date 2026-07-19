"""Public core API."""

from __future__ import annotations

from .envs import EnvironmentProvider, default_providers
from .models import OS, Geometry, LaunchRequest, PythonEnv, ShellType
from .opencode import OpencodeSession, find_session, list_sessions, resume_command
from .platform import conda_root, current_os, which
from .terminals import TerminalLauncher, all_launchers, pick
from .window import move_active_window


def resolve_env(name: str | None, providers: list[EnvironmentProvider] | None = None) -> PythonEnv | None:
    if not name:
        return None
    providers = providers or default_providers()
    for p in providers:
        env = p.find(name)
        if env:
            return env
    return None


def launch(request: LaunchRequest) -> int:
    """High-level: prepare runner commands, spawn terminal, move window.

    Returns the launcher pid (or 0 if unknown)."""

    # Build the inner command list that will run inside the terminal.
    shell = _shell_for(request)
    os_ = current_os()

    commands: list[str] = []
    if request.env:
        for p in default_providers():
            if p.name == request.env.kind:
                act = p.activation(request.env, shell, os_)
                commands += act.commands
                break
    if request.opencode_session:
        commands.append(resume_command(request.opencode_session))
    commands += request.commands

    req = LaunchRequest(
        env=request.env,
        cwd=request.cwd,
        commands=commands,
        title=request.title,
        geometry=request.geometry,
        terminal=request.terminal,
        shell=request.shell,
        opencode_session=request.opencode_session,
        hold=request.hold,
    )

    launcher = pick(req.terminal)
    if launcher is None:
        raise RuntimeError("No usable terminal launcher found on this system")
    result = launcher.spawn(req)

    if req.geometry.any():
        move_active_window(req.geometry)
    return result.pid or 0


def _shell_for(request: LaunchRequest) -> ShellType:
    if request.shell:
        s = request.shell.lower()
        if s in ("cmd", "cmd.exe"):
            return ShellType.CMD
        if s in ("powershell", "pwsh", "ps"):
            return ShellType.POWERSHELL
        if s in ("bash", "sh", "zsh", "unix"):
            return ShellType.UNIX
    return TerminalLauncher.default_shell(current_os())  # type: ignore[name-defined]


__all__ = [
    "resolve_env",
    "launch",
    "Geometry",
    "LaunchRequest",
    "OS",
    "PythonEnv",
    "ShellType",
    "OpencodeSession",
    "list_sessions",
    "find_session",
    "resume_command",
    "current_os",
    "conda_root",
    "which",
    "pick",
    "all_launchers",
    "move_active_window",
]


# `TerminalLauncher` is referenced above; import lazily to avoid a circular import.
