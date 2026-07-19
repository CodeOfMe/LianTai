"""Tests for Config loading (TOML + defaults)."""

from __future__ import annotations

from liantai.config import Config


def test_defaults_when_no_file(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "path", staticmethod(lambda: str(tmp_path / "nope.toml")))
    cfg = Config.load()
    assert cfg.default_terminal is None
    assert cfg.default_env is None
    assert cfg.hold is True
    assert cfg.default_geometry == {}


def test_load_toml(tmp_path, monkeypatch):
    if not hasattr(__import__("tomllib", fromlist=["x"]), "loads"):
        # Python < 3.11: tomllib unavailable; skip
        import pytest

        pytest.skip("tomllib not available on this Python")
    cfg_path = tmp_path / "config.toml"
    cfg_path.write_text(
        'terminal = "wt"\nenv = "dev"\nshell = "powershell"\nhold = false\n'
        "[geometry]\nx = 10\ny = 20\nwidth = 1000\nheight = 700\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(Config, "path", staticmethod(lambda: str(cfg_path)))
    cfg = Config.load()
    assert cfg.default_terminal == "wt"
    assert cfg.default_env == "dev"
    assert cfg.default_shell == "powershell"
    assert cfg.hold is False
    assert cfg.default_geometry == {"x": 10, "y": 20, "width": 1000, "height": 700}


def test_load_toml_malformed_falls_back(tmp_path, monkeypatch):
    cfg_path = tmp_path / "bad.toml"
    cfg_path.write_text("this is not = valid = toml ==", encoding="utf-8")
    monkeypatch.setattr(Config, "path", staticmethod(lambda: str(cfg_path)))
    cfg = Config.load()
    # Malformed -> defaults
    assert cfg.default_terminal is None
