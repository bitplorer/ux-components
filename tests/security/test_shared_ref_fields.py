"""World state is ``RefState(shared=True)``: one value for every visitor.

A visitor's own input stays per visitor. Locks which fields are which, and
that a shared write by A is on B's page while A's own input is not.
"""
from __future__ import annotations

from tests.security.test_visitor_isolation import _CLIENT_A, _CLIENT_B, _boot, _get, _html, _post
from tests.visitor_flow import page_controls
from ux_components.activityfeed import ActivityFeed
from ux_components.kpistrip import KpiStrip
from ux_components.login import Login

SHARED = {
    KpiStrip: ("bag", "held", "placed"),
    ActivityFeed: ("items",),
}
PER_VISITOR = {
    Login: ("email", "name"),
}


def _field(cls, name):
    return next(vars(klass)[name] for klass in cls.mro() if name in vars(klass))


def test_world_state_fields_are_shared():
    wrong = [f"{cls.__name__}.{name}" for cls, names in SHARED.items() for name in names if not _field(cls, name).shared]
    assert wrong == []


def test_a_visitors_own_fields_are_not_shared():
    wrong = [f"{cls.__name__}.{name}" for cls, names in PER_VISITOR.items() for name in names if _field(cls, name).shared]
    assert wrong == []


def _click(asgi, client, action, form=None, **sealed):
    ctrl = next(
        c for c in page_controls(_get(asgi, client).text)
        if c["action"] == action and all(c["sealed"].get(k) == v for k, v in sealed.items())
    )
    r = _post(asgi, ctrl, form or {}, client)
    assert r.status_code == 200, (action, r.text)
    return _html(r)


def test_activity_feed_end_is_the_same_for_every_reader():
    """Once A has loaded the whole shared log, B's page says so too and has no dead "Load earlier"."""
    _app, asgi, inst = _boot(ActivityFeed, None)
    _click(asgi, _CLIENT_A, "actfeed.more")
    a_repaint = _click(asgi, _CLIENT_A, "actfeed.more")
    assert "Beginning of the house." in a_repaint
    b_page = _get(asgi, _CLIENT_B).text
    assert "Beginning of the house." in b_page
    assert "actfeed.more" not in b_page
    assert inst.has_more is False and inst.cursor == "end"


def test_shared_rows_are_clipped_and_bounded():
    """One visitor cannot grow every page: text is clipped and only the last rows stay."""
    _app, asgi, log = _boot(ActivityFeed, None)
    log.items = tuple(f"a{i}" for i in range(ActivityFeed.MAX_ROWS))
    _click(asgi, _CLIENT_A, "actfeed.more")
    assert len(log.items) == ActivityFeed.MAX_ROWS
    assert log.items[-1] in ActivityFeed.REST
