"""Next-round kit: sidebar, breadcrumb, stepper, carousel, calendar, select, otp, plans."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ux_compose import App, HAS_DOM, ValidationError
from ux_components import (
    Calendar,
    Carousel,
    Otp,
    Plans,
    Sidebar,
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


def test_sidebar_select_and_fold():
    app = _boot(Sidebar, strict_caps=False)
    html = _html(app, "sidebar")
    assert "A quiet desk" in html
    app.dispatch("sidebar.select", key="catalog")
    html = _html(app, "sidebar")
    assert "Winter list" in html
    assert 'data-active="catalog"' in html
    app.dispatch("sidebar.toggle")
    inst = app.behavior.get("sidebar")
    assert bool(inst.collapsed)
    html = _html(app, "sidebar")
    assert 'data-collapsed="1"' in html
    assert "Open" in html


def test_carousel_wraps():
    app = _boot(Carousel, strict_caps=False)
    app.dispatch("carousel.next")
    inst = app.behavior.get("carousel")
    assert str(inst.slide) == "oak"
    html = _html(app, "carousel")
    assert "Oak serving board" in html
    assert "Previous slide" in html
    assert "Next slide" in html
    if HAS_DOM:
        assert 'data-channel-id="carousel"' in html
        assert 'id="carousel-next"' in html
        assert 'id="carousel-dot-oak"' in html
        assert 'id="carousel-thumb"' in html
        assert "translate3d(1.5rem" in html
        assert "transition-transform" in html
        assert "aria-roledescription" in html
        assert "h-72" in Carousel.class_stage
        assert "min-h-" not in Carousel.class_stage
        assert "absolute" in Carousel.class_dots_row
        assert "inset-x-0" in html
    app.dispatch("carousel.goto", key="clay")
    app.dispatch("carousel.next")
    inst = app.behavior.get("carousel")
    assert str(inst.slide) == "linen"


def test_calendar_month_and_pick():
    app = _boot(Calendar, strict_caps=False)
    html = _html(app, "calendar")
    assert "August 2026" in html
    assert "26" in html
    assert 'role="grid"' in html
    assert 'aria-selected="true"' in html
    assert 'role="row"' in html
    assert 'role="gridcell"' in html
    app.dispatch("calendar.next")
    html = _html(app, "calendar")
    assert "September 2026" in html
    assert 'data-month="2026-09"' in html
    app.dispatch("calendar.pick", day="2026-09-03")
    inst = app.behavior.get("calendar")
    assert str(inst.day) == "2026-09-03"
    html = _html(app, "calendar")
    assert "2026-09-03" in html
    assert 'aria-selected="true"' in html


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


def test_plans_choose():
    app = _boot(Plans, strict_caps=False)
    html = _html(app, "plans")
    assert "Atelier" in html
    assert "$96" in html
    assert 'role="radiogroup"' in html
    assert 'role="radio"' in html
    assert 'aria-checked="true"' in html
    app.dispatch("plans.choose", key="house")
    inst = app.behavior.get("plans")
    assert str(inst.value) == "house"
    html = _html(app, "plans")
    assert "Selected · House" in html
    assert 'data-value="house"' in html
