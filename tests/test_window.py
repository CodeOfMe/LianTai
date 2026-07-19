"""Tests for cross-platform window positioning helpers."""

from __future__ import annotations

import os

import pytest

from liantai.core.models import Geometry
from liantai.core.window import move_active_window


def test_geometry_empty_does_nothing(monkeypatch):
    called = {"v": False}

    def boom(*a, **k):
        called["v"] = True

    monkeypatch.setattr("liantai.core.window._windows_move", boom)
    # No geometry -> early return False without touching OS-specific helpers.
    assert move_active_window(Geometry(), wait_seconds=0) is False
    assert called["v"] is False


def test_geometry_x_only_triggers_move(monkeypatch):
    if os.name != "nt":
        pytest.skip("windows-only")
    captured = {}

    def fake_windows_move(g):
        captured["g"] = g
        return True

    monkeypatch.setattr("liantai.core.window._windows_move", fake_windows_move)
    assert move_active_window(Geometry(x=10, y=20), wait_seconds=0) is True
    assert captured["g"].x == 10 and captured["g"].y == 20


def test_geometry_full(monkeypatch):
    if os.name != "nt":
        pytest.skip("windows-only")
    captured = {}

    def fake_windows_move(g):
        captured["g"] = g
        return True

    monkeypatch.setattr("liantai.core.window._windows_move", fake_windows_move)
    g = Geometry(x=100, y=200, width=800, height=600)
    assert move_active_window(g, wait_seconds=0) is True
    assert captured["g"] == g
