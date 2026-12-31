"""Isolate the live-channel registry so tests do not leak Caps across cases.

Outside dev, ux-behavior refuses to attach Channel without a secret.
When the environment has none, this session generates one. A test that
must observe a refusal builds a child process with the variable removed.
"""
from __future__ import annotations

import importlib
import os
import secrets
import sys
from pathlib import Path

import pytest

if not os.environ.get("UX_CHANNEL_SECRET"):
    os.environ["UX_CHANNEL_SECRET"] = secrets.token_urlsafe(32)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Keep import-isolation tests in source order even if randomly is on."""
    del config
    indexes = {id(item): index for index, item in enumerate(items)}
    yield
    slots = [
        index
        for index, item in enumerate(items)
        if item.get_closest_marker("import_isolation")
    ]
    pinned = sorted((items[index] for index in slots), key=lambda item: indexes[id(item)])
    for slot, item in zip(slots, pinned):
        items[slot] = item


@pytest.fixture(autouse=True)
def _clear_compose_live_channel():
    try:
        from ux_compose.wire.caps import register_live_channel
    except Exception:
        yield
        return
    register_live_channel(None)
    try:
        yield
    finally:
        register_live_channel(None)


@pytest.fixture
def gallery(monkeypatch):
    """A browser in ``apps/gallery``. https: it sends the Secure __Host- cookie of the visitor back."""
    from starlette.testclient import TestClient

    monkeypatch.setenv("UX_CHANNEL_ENV", "development")
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "apps" / "gallery"))
    for name in ("app", "document", "settings", "shown"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    return TestClient(importlib.import_module("app").asgi, base_url="https://testserver")


@pytest.fixture
def app_folder(tmp_path: Path) -> Path:
    """What ``uxcompose add`` needs of an app."""
    (tmp_path / "app.py").write_text("# app\n", encoding="utf-8")
    (tmp_path / "routes").mkdir()
    css = tmp_path / "assets" / "css"
    css.mkdir(parents=True)
    (css / "input.css").write_text('@import "tailwindcss";\n', encoding="utf-8")
    return tmp_path
