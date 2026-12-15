"""Single source of truth for project-root discovery.

``brandly_cli.layout.resolve_brandly_root`` is the single implementation of
the walk-up algorithm that looks for a ``.brandly`` marker. Both the CLI
(read/resume mode) and the web studio must use it so they agree on the
project root when no ``--root`` is supplied.

Previously the walk-up loop was duplicated in ``brandly_cli.cli._get_root``
and ``brandly_cli.web.server._discover_root``.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from brandly_cli import layout
from brandly_cli.cli import _get_root
from brandly_cli.web import server
from brandly_cli.web.server import create_app


class _Ctx:
    """Minimal stand-in for a click.Context — only ``obj`` is consulted."""

    def __init__(self, root: str | None = None) -> None:
        self.obj: dict = {"root": root} if root else {}


def _nest(tmp_path: Path, monkeypatch) -> tuple[Path, Path]:
    """``<tmp>/home/.brandly`` exists; cwd is ``<tmp>/home/Videos/Platform``."""
    home = tmp_path / "home"
    (home / ".brandly").mkdir(parents=True)
    sub = home / "Videos" / "Platform"
    sub.mkdir(parents=True)
    monkeypatch.chdir(sub)
    monkeypatch.delenv("ROOT", raising=False)
    return home, sub


class TestResolveBrandlyRoot:
    def test_finds_nearest_ancestor_store(self, tmp_path: Path, monkeypatch) -> None:
        home, _ = _nest(tmp_path, monkeypatch)
        assert layout.resolve_brandly_root() == home.resolve()

    def test_falls_back_to_start_when_no_store(
        self, tmp_path: Path, monkeypatch
    ) -> None:
        sub = tmp_path
        for i in range(14):  # nest past the 10-level walk-up limit
            sub = sub / f"l{i}"
        sub.mkdir(parents=True)
        monkeypatch.chdir(sub)

        assert layout.resolve_brandly_root() == sub.resolve()
        assert layout.resolve_brandly_root(start=tmp_path) == tmp_path.resolve()


class TestSingleSourceOfTruth:
    def test_cli_read_mode_agrees_with_layout_resolve_brandly_root(
        self, tmp_path: Path, monkeypatch
    ) -> None:
        home, _ = _nest(tmp_path, monkeypatch)
        assert _get_root(_Ctx()) == layout.resolve_brandly_root() == home.resolve()

    def test_cli_calls_layout_resolve_brandly_root_not_a_local_copy(
        self, tmp_path: Path, monkeypatch
    ) -> None:
        home, sub = _nest(tmp_path, monkeypatch)
        sentinel = sub.resolve()  # differs from home.resolve()

        calls: list = []

        def fake(start: Path | None = None) -> Path:
            calls.append(start)
            return sentinel

        # cli imports ``from brandly_cli import layout`` so patching the module
        # attribute is seen by cli._get_root at call time.
        with patch(
            "brandly_cli.layout.resolve_brandly_root", side_effect=fake, create=True
        ):
            assert _get_root(_Ctx()) == sentinel
            assert calls, "cli._get_root must call layout.resolve_brandly_root"

    def test_web_server_uses_shared_resolve_brandly_root(
        self, tmp_path: Path, monkeypatch
    ) -> None:
        home, _ = _nest(tmp_path, monkeypatch)

        app = create_app()
        assert app.state.root == layout.resolve_brandly_root() == home.resolve()

        # No local duplicate: the server must not re-implement the walk-up.
        assert not hasattr(server, "_discover_root")
