"""Presence widgets: dialog and table. Public verbs, Caps, attach-on-morph.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ux_compose import App, HAS_DOM
from ux_components import (
    Dialog,
    Table,
)


def _boot(*classes, **kwargs):
    app = App.boot("KitChrome", **kwargs)
    app.add(*classes)
    return app


def _html(app, cid: str) -> str:
    inst = app.behavior.get(cid)
    if HAS_DOM:
        return inst.__render__(pretty=False)
    return str(inst.render())


def test_dialog_ask_then_cap():
    done = []
    app = _boot(Dialog(title="Delete the oak board?", on_confirm=done.append), strict_caps=False)
    app.dispatch("dialog.ask", id="oak-02")
    inst = app.behavior.get("dialog")
    assert bool(inst.open)
    html = _html(app, "dialog")
    assert "<dialog" in html
    assert "aria-describedby" in html
    assert "Delete the oak board?" in html
    assert "Close" in html and "Confirm" in html
    app.dispatch("dialog.confirm", id="oak-02")
    assert done == ["oak-02"]
    assert not bool(inst.open)
    assert str(inst.target or "") == ""

    strict = _boot(Dialog, strict_caps=True)
    with pytest.raises(Exception):
        strict.dispatch("dialog.confirm")


def test_a_text_from_on_confirm_is_shown_as_a_notice():
    app = _boot(Dialog(on_confirm=lambda target: f"gone:{target}"), strict_caps=False)
    app.dispatch("dialog.ask", id="linen-01")
    assert "gone:linen-01" in str(app.dispatch("dialog.confirm", id="linen-01"))
    assert not app.behavior.get("dialog").open


def test_dialog_open_close():
    app = _boot(Dialog, strict_caps=False)
    closed = _html(app, "dialog")
    assert "swipe.horizontal" not in closed
    assert 'data-channel-id="dialog"' in closed or "data_channel_id" in closed

    app.dispatch("dialog.ask", id="oak-02")
    html = _html(app, "dialog")
    assert 'data-open="1"' in html
    assert 'id="dialog-panel"' in html
    assert 'id="dialog-dismiss"' in html
    assert 'id="dialog-confirm"' in html
    assert "swipe.down" in html
    assert "swipe.horizontal" not in html
    assert "translate" not in Dialog().class_panel
    app.dispatch("dialog.cancel")
    inst = app.behavior.get("dialog")
    assert not bool(inst.open)
    html = _html(app, "dialog")
    assert "dialog-panel" not in html


def test_table_sort_select_archive():
    pieces = {"linen": ("Work shirt", "110"), "oak": ("Serving board", "72"), "clay": ("Pourer", "9")}

    def archive(keys):
        for key in keys:
            del pieces[key]
        return f"Archived {len(keys)}"

    app = _boot(
        Table(columns=(("name", "Piece"), ("price", "Price")), rows=lambda: tuple(pieces.items()), on_archive=archive),
        strict_caps=False,
    )
    app.dispatch("table.sort_by", key="price")
    html = _html(app, "table")
    assert html.index("Pourer") < html.index("Serving board") < html.index("Work shirt")  # 9, 72, 110
    assert html.count('aria-sort="ascending"') == 1
    app.dispatch("table.select_row", key="oak")
    inst = app.behavior.get("table")
    assert tuple(inst.selected) == ("oak",)
    app.dispatch("table.select_all")
    assert set(inst.selected) == set(pieces)
    app.dispatch("table.select_all", on=False)
    assert tuple(inst.selected) == ()
    app.dispatch("table.select_row", key="oak")
    assert "Archived 1" in str(app.dispatch("table.archive", shown="['oak']"))
    html = _html(app, "table")
    assert "Serving board" not in html
    assert "Work shirt" in html

    strict = _boot(Table, strict_caps=True)
    with pytest.raises(Exception):
        strict.dispatch("table.archive")


HAS_CHANNEL = importlib.util.find_spec("ux_channel") is not None
HAS_FASTAPI = importlib.util.find_spec("fastapi") is not None
HAS_CEK = importlib.util.find_spec("cek_host") is not None


def test_an_opened_dialog_is_open_on_that_visitors_next_page_load():
    """An expired Cap is replaced from a new page load, so its button must be there (ux-channel #275)."""
    from tests import visitor_flow

    _app, asgi, _inst = visitor_flow.boot(Dialog)
    cookie, html = visitor_flow.visit(asgi)
    assert "dialog.confirm" not in html
    assert visitor_flow.post(asgi, cookie, visitor_flow.browser_intent(html, "dialog.ask")).status_code == 200
    page = visitor_flow.visit(asgi, cookie)[1]
    assert visitor_flow.post(asgi, cookie, visitor_flow.browser_intent(page, "dialog.confirm")).status_code == 200
    assert "dialog.confirm" not in visitor_flow.visit(asgi)[1]  # another visitor
