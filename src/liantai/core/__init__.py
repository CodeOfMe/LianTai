"""Public core API."""

from __future__ import annotations

from .agents import (
    AgentInvocation,
    AgentLaunchConfig,
    AgentProvider,
    AgentSession,
)
from .agents import (
    default_providers as default_agent_providers,
)
from .agents import (
    get as get_agent,
)
from .agents import (
    installed as installed_agents,
)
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

    shell = _shell_for(request)
    os_ = current_os()

    commands: list[str] = []
    if request.env:
        for p in default_providers():
            if p.name == request.env.kind:
                act = p.activation(request.env, shell, os_)
                commands += act.commands
                break
    if request.agent_session and request.agent_id:
        agent = get_agent(request.agent_id)
        if agent:
            commands.append(agent.resume_command(request.agent_session, no_replay=request.no_replay))
    elif request.opencode_session:
        # Backwards-compat shorthand.
        agent = get_agent("opencode")
        if agent:
            commands.append(agent.resume_command(request.opencode_session, no_replay=request.no_replay))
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
        agent_id=request.agent_id,
        agent_session=request.agent_session,
        no_replay=request.no_replay,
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
    return TerminalLauncher.default_shell(current_os())


__all__ = [
    "resolve_env",
    "launch",
    "Geometry",
    "LaunchRequest",
    "OS",
    "PythonEnv",
    "ShellType",
    "OpencodeSession",
    "AgentInvocation",
    "AgentLaunchConfig",
    "AgentProvider",
    "AgentSession",
    "list_sessions",
    "find_session",
    "resume_command",
    "current_os",
    "conda_root",
    "which",
    "pick",
    "all_launchers",
    "move_active_window",
    "default_agent_providers",
    "get_agent",
    "installed_agents",
]
