# LianTai (莲台)

> Cross-platform launcher: open a terminal, activate a conda / venv Python environment,
> optionally resume an [opencode](https://opencode.ai) session, and place the window
> anywhere on screen — from one command.

跨平台终端启动器：一条命令开新终端、激活 conda 或 venv 的 Python 环境、续接 opencode 对话
session，并可以把窗口放到屏幕任意位置。

## Why

Tabby / Windows Terminal / iTerm2 each have their own profile system, and none of them
know about conda environments or opencode sessions. LianTai bridges that gap with a
single, dependency-free Python CLI that works on Windows, macOS, and Linux.

## Install

```bash
pip install liantai
# or from source:
pip install .
```

Requires Python ≥ 3.9. No runtime dependencies (optional `rich` for prettier output).

## Quick start

```bash
# List discovered Python environments
liantai envs

# List opencode sessions
liantai sessions

# Open a terminal, activate conda env 'dev', do nothing else
liantai --env dev

# Open a terminal, activate 'dev', and resume an opencode session
liantai --env dev --opencode ses_0858eeaa6ffeSOGKMMSZslLEhf

# Open Windows Terminal at (100,100) sized 1200x800
liantai --env dev --terminal wt --geometry 100,100,1200,800

# Run an arbitrary command after activation
liantai --env dev -- python -c "import sys; print(sys.executable)"
```

## Commands

| Action | Example |
| --- | --- |
| Open terminal + activate env | `liantai --env dev` |
| Resume opencode session | `liantai -o ses_xxx` |
| Place window | `liantai -g 100,100,1200,800` |
| Use a specific terminal | `liantai -t wt` / `-t tabby` / `-t iterm2` / `-t gnome-terminal` |
| List envs | `liantai envs` |
| List opencode sessions | `liantai sessions` |
| Show resolved paths | `liantai where` |
| List terminals | `liantai terminals` |

## Configuration (optional)

`~/.config/liantai/config.toml`:

```toml
terminal = "wt"
env = "dev"
shell = "powershell"
cwd = "C:\\Users\\frede"
hold = true

[geometry]
x = 100
y = 100
width = 1400
height = 900
```

## Supported terminals

- **Windows**: Windows Terminal (`wt`), Tabby, ConEmu, plain `cmd.exe`
- **macOS**: Terminal.app, iTerm2
- **Linux**: gnome-terminal, Konsole, Kitty, Alacritty, xterm

The first available launcher on the current OS is used unless `-t` is given.

## Window positioning

- Windows: `SetWindowPos` via `ctypes` (no extra deps)
- macOS: AppleScript `System Events`
- Linux: `wmctrl` or `xdotool` (auto-detected)

## License

MIT — © CodeOfMe