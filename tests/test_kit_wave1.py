"""Wave-1 kit: action sheet, context menu, typeahead, pull-to-refresh."""
from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ux_compose import App, HAS_DOM
from ux_components import PullRefresh, Typeahead


def _boot(*classes, **kwargs):
    app = App.boot("KitWave1", **kwargs)
    app.add(*classes)
    return app


def _html(app, cid: str) -> str:
    inst = app.behavior.get(cid)
    if HAS_DOM:
        return inst.__render__(pretty=False)
    return str(inst.render())


def _morph_html(ops) -> str:
    chunks = []
    for op in ops or []:
        if isinstance(op, dict):
            chunks.append(str(op.get("html") or ""))
            chunks.append(str(op.get("target") or ""))
            continue
        payload = getattr(op, "payload", None)
        if isinstance(payload, dict):
            chunks.append(str(payload.get("html") or ""))
            chunks.append(str(payload.get("target") or ""))
        chunks.append(str(op))
    return "\n".join(chunks)


def test_typeahead_query_and_pick():
    app = _boot(Typeahead, strict_caps=False)
    html = _html(app, "typeahead")
    assert "input delay:300" in html
    assert 'id="typeahead-q"' in html
    assert 'id="typeahead-hits"' in html
    assert "Linen work shirt" in html
    app.dispatch("typeahead.query_hits", q="oak")
    html = _html(app, "typeahead")
    assert "Oak serving board" in html
    assert "Clay pourer" not in html
    app.dispatch("typeahead.query_hits", q="l")
    html = _html(app, "typeahead")
    assert "Linen work shirt" in html
    assert "Wool throw" not in html
    app.dispatch("typeahead.query_hits", q="")
    html = _html(app, "typeahead")
    assert "Oak serving board" in html
    app.dispatch("typeahead.pick", key="Oak stool")
    inst = app.behavior.get("typeahead")
    assert str(inst.value) == "Oak stool"


def test_typeahead_live_morphs_hits_not_field():
    """A pause-fired Result must not resend the focused field."""
    app = _boot(Typeahead, strict_caps=False)
    inst = app.behavior.get("typeahead")
    ops = inst.query_hits(q="oak")
    blob = _morph_html(ops)
    assert "typeahead-hits" in blob
    assert "typeahead-q" not in blob
    assert 'name="q"' not in blob
    assert "Oak serving board" in blob
    ops = inst.query_hits(q="Ln")
    blob = _morph_html(ops)
    assert "typeahead-hits" in blob
    assert "No pieces match" in blob
    assert 'name="q"' not in blob


def test_pullrefresh_grows_then_catches():
    app = _boot(PullRefresh, strict_caps=False)
    html = _html(app, "pullrefresh")
    assert "swipe.vertical" in html
    assert "swipe.down" in html
    inst = app.behavior.get("pullrefresh")
    n0 = len(inst._rows())
    app.dispatch("pullrefresh.refresh")
    assert len(inst._rows()) == n0 + 1
    for _ in range(8):
        app.dispatch("pullrefresh.refresh")
    assert str(inst.phase) == "caught"
    html = _html(app, "pullrefresh")
    assert "Caught up" in html
