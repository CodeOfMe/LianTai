"""Cross-platform window positioning."""

from __future__ import annotations

import subprocess
import time

from .models import OS, Geometry
from .platform import current_os


def move_active_window(geometry: Geometry, wait_seconds: float = 1.5) -> bool:
    """Move/resize the most recently focused window to `geometry`.

    Best-effort: returns True if any operation succeeded. The caller should
    give the newly spawned window time to appear (hence `wait_seconds`).
    """

    if not geometry.any():
        return False
    os_ = current_os()
    time.sleep(wait_seconds)
    if os_ == OS.WINDOWS:
        return _windows_move(geometry)
    if os_ == OS.MACOS:
        return _macos_move(geometry)
    return _linux_move(geometry)


# ----------------------- Windows -----------------------


def _windows_move(g: Geometry) -> bool:
    try:
        import ctypes
        from ctypes import wintypes

        SWP_NOZORDER = 0x0004
        SWP_SHOWWINDOW = 0x0040

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False

        # Pull current rect so unspecified fields keep their current value.
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        x = g.x if g.x is not None else rect.left
        y = g.y if g.y is not None else rect.top
        w = g.width if g.width is not None else (rect.right - rect.left)
        h = g.height if g.height is not None else (rect.bottom - rect.top)

        flags = SWP_NOZORDER | SWP_SHOWWINDOW
        ok = user32.SetWindowPos(hwnd, 0, x, y, w, h, flags)
        return bool(ok)
    except Exception:
        return False


# ----------------------- macOS -----------------------


def _macos_move(g: Geometry) -> bool:
    try:
        script_lines = ['tell application "System Events" to set frontWin to front window']
        if g.x is not None and g.y is not None and g.width is not None and g.height is not None:
            g.x + g.width
            g.y + g.height
            script_lines.append(f'set position of frontWin to {{{g.x}, {g.y}}}')
            script_lines.append(f'set size of frontWin to {{{g.width}, {g.height}}}')
        elif g.x is not None and g.y is not None:
            script_lines.append(f'set position of frontWin to {{{g.x}, {g.y}}}')
        elif g.width is not None and g.height is not None:
            script_lines.append(f'set size of frontWin to {{{g.width}, {g.height}}}')
        if len(script_lines) == 1:
            return False
        script = "\n".join(script_lines)
        subprocess.run(["osascript", "-e", script], check=False)
        return True
    except Exception:
        return False


# ----------------------- Linux (wmctrl / xdotool) ----


def _linux_move(g: Geometry) -> bool:
    from .platform import which

    if which("wmctrl"):
        try:
            x = g.x if g.x is not None else 0
            y = g.y if g.y is not None else 0
            w = g.width if g.width is not None else -1
            h = g.height if g.height is not None else -1
            # 0,r means gravity=NorthWest, move-only-ok
            args = ["wmctrl", "-r", ":ACTIVE:", "-e", f"0,{x},{y},{w},{h}"]
            subprocess.run(args, check=False)
            return True
        except Exception:
            return False
    if which("xdotool"):
        try:
            if g.x is not None and g.y is not None:
                subprocess.run(["xdotool", "getactivewindow", "windowmove", str(g.x), str(g.y)], check=False)
            if g.width is not None and g.height is not None:
                subprocess.run(
                    ["xdotool", "getactivewindow", "windowsize", str(g.width), str(g.height)],
                    check=False,
                )
            return True
        except Exception:
            return False
    return False


__all__ = ["move_active_window"]
