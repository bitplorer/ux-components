"""Next-round kit: sidebar, breadcrumb, stepper, carousel, calendar, select, otp, plans."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ux_compose import App, HAS_DOM, ValidationError
from ux_components import (
    Otp,
)


def _boot(*classes, **kwargs):
    app = App.boot("KitNext", **kwargs)
    app.add(*classes)
    return app


def _html(app, cid: str) -> str:
    inst = app.behavior.get(cid)
    if HAS_DOM:
        return inst.__render__(pretty=False)
    return str(inst.render())


class Code(Otp):
    id = "otp"

    def on_verify(self, code):
        return None if code == "123456" else "This code is not valid."


def test_otp_attach_and_verify():
    app = _boot(Code, strict_caps=False)
    with pytest.raises(ValidationError) as refused:
        app.dispatch("otp.verify", code="12")
    assert refused.value.fields == {"code": "Enter all six digits."}
    inst = app.behavior.get("otp")
    assert not bool(inst.ok)
    with pytest.raises(ValidationError) as refused:
        app.dispatch("otp.verify", code="000000")
    inst = app.behavior.get("otp")
    assert not bool(inst.ok)
    assert "not valid" in refused.value.fields["code"]
    app.dispatch("otp.verify", code="123456")
    inst = app.behavior.get("otp")
    assert bool(inst.ok)
    assert "123456" not in repr(vars(inst))  # never stored
    html = _html(app, "otp")
    assert "Code accepted" in html
    assert "The secret is cleared." in html

    strict = _boot(Code, strict_caps=True)
    with pytest.raises(Exception):
        strict.dispatch("otp.verify", code="123456")
