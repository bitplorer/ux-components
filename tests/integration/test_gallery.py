"""The gallery starts, and has a page for each component."""
import importlib
import sys
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from starlette.testclient import TestClient

GALLERY = Path(__file__).resolve().parents[2] / "apps" / "gallery"


def test_each_component_has_a_page(monkeypatch):
    monkeypatch.setenv("UX_CHANNEL_ENV", "development")
    monkeypatch.syspath_prepend(str(GALLERY))
    for name in ("app", "document", "settings", "shown"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    shown = importlib.import_module("shown")
    client = TestClient(importlib.import_module("app").asgi)
    assert 'id="orders"' in client.get("/").text
    for name, component in shown.SHOWN.items():
        assert f'id="{component.id}"' in client.get(f"/show/{name}").text, name
