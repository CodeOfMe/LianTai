"""LianTai command-line interface.

Examples
--------
  # Open a default terminal, activate conda env 'dev', run nothing else
  liantai --env dev

  # Open a terminal and resume an opencode session
  liantai --env dev --opencode ses_0858eeaa6ffeSOGKMMSZslLEhf

  # Or, agent-agnostic form (works for codex/claude/cursor/gemini too)
  liantai --env dev --agent opencode --session ses_xxx

  # List opencode sessions
  liantai sessions

  # List installed AI agent CLIs
  liantai agents

  # List discovered Python environments
  liantai envs

  # Open Windows Terminal at a specific position/size
  liantai --env dev --terminal wt --geometry 100,100,1200,800

  # Run an arbitrary command after activation
  liantai --env dev -- python -c "import sys; print(sys.executable)"
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from . import __version__
from .config import Config
from .core import (
    Geometry,
    LaunchRequest,
    all_launchers,
    current_os,
    default_providers,
    find_session,
    get_agent,
    installed_agents,
    launch,
    list_sessions,
    resolve_env,
)


def _safe_text(*msg) -> str:
    text = " ".join(str(m) for m in msg)
    enc = getattr(sys.stdout, "encoding", None) or "utf-8"
    return text.encode(enc, errors="replace").decode(enc, errors="replace")


def _print(*msg) -> None:
    print(_safe_text(*msg), file=sys.stdout)


def _err(*msg) -> None:
    print(_safe_text(*msg), file=sys.stderr)


def _parse_geometry(s: str) -> Geometry:
    parts = s.split(",")
    nums: list[int | None] = []
    for p in parts:
        p = p.strip()
        if p == "" or p == "-":
            nums.append(None)
            continue
        try:
            nums.append(int(p))
        except ValueError as e:
            raise argparse.ArgumentTypeError(f"Invalid geometry part: {p!r}") from e
    while len(nums) < 4:
        nums.append(None)
    if len(nums) > 4:
        raise argparse.ArgumentTypeError("Geometry must be x,y,width,height")
    return Geometry(x=nums[0], y=nums[1], width=nums[2], height=nums[3])


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="liantai",
        description="LianTai (莲台) - cross-platform terminal launcher with conda/venv activation and opencode session resume.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("-V", "--version", action="version", version=f"liantai {__version__}")
    p.add_argument("-v", "--verbose", action="count", default=0, help="increase verbosity (-v, -vv)")
    p.add_argument("-q", "--quiet", action="store_true", help="suppress informational output")

    sub = p.add_subparsers(dest="command")

    # default launch command (no subcommand)
    p.add_argument("--env", "-e", help="Python environment to activate (conda env name or venv path)")
    p.add_argument("--cwd", "-d", help="working directory for the new terminal")
    p.add_argument("--terminal", "-t", help="terminal launcher id (wt, tabby, conemu, cmd, iterm2, ...)")
    p.add_argument("--shell", help="preferred shell inside the terminal (powershell, cmd, bash)")
    p.add_argument("--title", help="window/tab title")
    p.add_argument(
        "--geometry",
        "-g",
        type=_parse_geometry,
        help="window geometry: x,y,width,height (any value may be '-' to leave unchanged)",
    )
    p.add_argument("--no-hold", action="store_true", help="close the terminal when commands finish")
    p.add_argument("--opencode", "-o", help="opencode session id to resume inside the terminal (shorthand for --agent opencode)")
    p.add_argument("--agent", "-a", help="AI agent CLI to resume: opencode, codex, claude, cursor, gemini")
    p.add_argument("--session", help="agent session id to resume (paired with --agent)")
    p.add_argument("--no-replay", action="store_true", default=False, help="pass --no-replay to opencode (only valid with --mini)")
    p.add_argument("extra", nargs=argparse.REMAINDER, help="command to run after activation (use -- first)")

    # sessions
    sp = sub.add_parser("sessions", help="list opencode sessions")
    sp.add_argument("-n", "--limit", type=int, default=30)
    sp.add_argument("--all", action="store_true", help="include archived sessions")

    # envs
    sub.add_parser("envs", help="list discovered Python environments")

    # terminals
    sub.add_parser("terminals", help="list available terminal launchers")

    # agents
    sub.add_parser("agents", help="list installed AI agent CLIs (opencode, codex, claude, ...)")

    # agent-sessions
    sp = sub.add_parser("agent-sessions", help="list sessions for a given agent")
    sp.add_argument("--agent", "-a", default="opencode")
    sp.add_argument("-n", "--limit", type=int, default=30)
    sp.add_argument("--all", action="store_true", help="include archived sessions")

    # where
    sp = sub.add_parser("where", help="show resolved paths (opencode db, conda root, etc.)")

    return p


def cmd_sessions(args) -> int:
    sessions = list_sessions(limit=args.limit, include_archived=args.all)
    if not sessions:
        _err("No opencode sessions found at", _opencode_db_desc())
        return 1
    for s in sessions:
        flag = " [archived]" if s.archived else ""
        _print(f"{s.id}  {s.title}{flag}")
        _print(f"    dir: {s.directory}")
    return 0


def cmd_envs() -> int:
    any_env = False
    for p in default_providers():
        envs = p.list()
        if not envs:
            continue
        _print(f"[{p.name}]")
        for e in envs:
            mark = "*" if e.is_active else " "
            _print(f"  {mark} {e.name:<20} {e.kind:<6} {e.python}")
        any_env = True
    return 0 if any_env else 1


def cmd_terminals() -> int:
    os_ = current_os()
    _print(f"OS: {os_.value}")
    found = False
    for t in all_launchers():
        if t.is_available():
            _print(f"  [x] {t.id:<14} {t.name}")
            found = True
        else:
            _print(f"  [ ] {t.id:<14} {t.name}")
    return 0 if found else 1


def cmd_agents() -> int:
    installed = installed_agents()
    if not installed:
        _err("No AI agent CLIs found on PATH.")
        return 1
    for p in installed:
        _print(f"  [x] {p.id:<10} {p.display_name}")
    return 0


def cmd_agent_sessions(args) -> int:
    agent = get_agent(args.agent)
    if agent is None:
        _err(f"Unknown agent: {args.agent}")
        return 2
    sessions = agent.list_sessions(limit=args.limit, include_archived=args.all)
    if not sessions:
        _err(f"No sessions for agent '{args.agent}'.")
        return 1
    for s in sessions:
        flag = " [archived]" if s.archived else ""
        _print(f"{s.id}  {s.title}{flag}")
        _print(f"    dir: {s.directory}")
    return 0


def cmd_where() -> int:
    from .core.opencode import db_path
    from .core.platform import conda_root

    _print("opencode db :", db_path())
    _print("conda root  :", conda_root() or "(not found)")
    return 0


def _opencode_db_desc() -> str:
    from .core.opencode import db_path

    return db_path()


def cmd_launch(args, cfg: Config) -> int:
    # Determine extra command (after a leading `--` if present).
    extra = list(args.extra or [])
    if extra and extra[0] == "--":
        extra = extra[1:]

    env_name = args.env or cfg.default_env
    env = resolve_env(env_name) if env_name else None
    if env_name and env is None:
        _err(f"Environment not found: {env_name}")
        return 2

    if args.opencode:
        oc_session = find_session(args.opencode)
        if oc_session is None:
            _err(f"Opencode session not found: {args.opencode}")
            return 2
        if not args.title:
            args.title = oc_session.title

    if args.agent and args.session:
        agent = get_agent(args.agent)
        if agent is None:
            _err(f"Unknown agent: {args.agent}")
            return 2
        if not agent.is_installed():
            _err(f"Agent CLI not installed: {args.agent}")
            return 2
        if not args.title:
            agent_session = agent.find_session(args.session)
            if agent_session:
                args.title = agent_session.title

    geom = args.geometry
    if geom is None and cfg.default_geometry:
        geom = Geometry(
            x=cfg.default_geometry.get("x"),
            y=cfg.default_geometry.get("y"),
            width=cfg.default_geometry.get("width"),
            height=cfg.default_geometry.get("height"),
        )

    request = LaunchRequest(
        env=env,
        cwd=args.cwd or cfg.default_cwd,
        commands=extra,
        title=args.title,
        geometry=geom or Geometry(),
        terminal=args.terminal or cfg.default_terminal,
        shell=args.shell or cfg.default_shell,
        opencode_session=args.opencode,
        agent_id=args.agent,
        agent_session=args.session,
        no_replay=args.no_replay,
        hold=(not args.no_hold) and cfg.hold,
    )
    pid = launch(request)
    if not args.quiet:
        _print(f"Spawned via {request.terminal or '(auto)'} (pid={pid})")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = Config.load()

    if args.command == "sessions":
        return cmd_sessions(args)
    if args.command == "envs":
        return cmd_envs()
    if args.command == "terminals":
        return cmd_terminals()
    if args.command == "agents":
        return cmd_agents()
    if args.command == "agent-sessions":
        return cmd_agent_sessions(args)
    if args.command == "where":
        return cmd_where()
    return cmd_launch(args, cfg)


if __name__ == "__main__":
    raise SystemExit(main())
