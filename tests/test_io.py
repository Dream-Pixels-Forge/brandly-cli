"""Single source of truth for timestamps and pure helpers in ``brandly_cli.io``.

``now_iso()`` is defined once in :mod:`brandly_cli.io`. Every module that
emits ``created_at``/``updated_at`` timestamps must import it from there
instead of redefining a local ``_now_iso()`` — otherwise a format change
requires editing several independent definitions and timestamps can diverge
across project.json, cost records, and timeline state.
"""

from __future__ import annotations

from datetime import datetime, timezone

import brandly_cli.minimax_client as minimax_client
import brandly_cli.project_manager as project_manager
import brandly_cli.web.state as web_state
from brandly_cli.io import datetime_iso, now_iso


def test_now_iso_returns_valid_iso8601_utc() -> None:
    """now_iso() yields a parseable, timezone-aware UTC ISO-8601 stamp.

    now_iso() is a thin wrapper over datetime_iso(): both return the same
    shape (we compare format, not value, since the two calls are microseconds
    apart).
    """
    stamp = now_iso()
    parsed = datetime.fromisoformat(stamp)
    assert parsed.tzinfo is not None
    assert parsed.utcoffset() == timezone.utc.utcoffset(None)
    dp = datetime.fromisoformat(datetime_iso())
    assert dp.tzinfo is not None
    assert dp.utcoffset() == timezone.utc.utcoffset(None)


def test_modules_reuse_io_now_iso_single_source() -> None:
    """project_manager, minimax_client and web.state must reuse io.now_iso.

    RED before the consolidation: each module defined its own local
    _now_iso() and did not import now_iso from io. After consolidation each
    module exposes now_iso (the very same function object as io.now_iso) and
    no longer defines a local _now_iso.
    """
    for mod in (project_manager, minimax_client, web_state):
        assert hasattr(mod, "now_iso"), (
            f"{mod.__name__} must import now_iso from brandly_cli.io"
        )
        assert mod.now_iso is now_iso, (
            f"{mod.__name__}.now_iso must be io.now_iso (single source of truth)"
        )
        assert not hasattr(mod, "_now_iso"), (
            f"{mod.__name__} must not define a local _now_iso"
        )
