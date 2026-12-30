from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_components.notifycenter import NotifyCenter


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    empty = {"empty": lambda x: {"items": [], "empty": x}}
    check_inputs(NotifyCenter, _open, items=lambda x: {"items": [("one", x)]}, **empty)
    check_inputs(NotifyCenter, _open, items=lambda x: {"items": lambda: [("one", x)]}, **empty)
    page = page_of(NotifyCenter)
    assert "3 new" in page and 'aria-expanded="false"' in page and "Text one" not in page


def test_what_came_after_the_page_stays_new():
    items, got = [("two", "Two"), ("one", "One")], []
    _app, asgi, _ = boot(NotifyCenter(items=lambda: items, on_read=got.append))
    ann, _html = visit(asgi)
    browser_post(asgi, ann, "notifycenter.show")
    press = browser_intent(visit(asgi, ann)[1], "notifycenter.mark_read")
    items.insert(0, ("three", "Three"))
    post(asgi, ann, press)
    post(asgi, ann, press)
    assert got == [("two", "one")]
    assert "1 new" in visit(asgi, ann)[1] and "3 new" in visit(asgi)[1]
    browser_post(asgi, ann, "notifycenter.mark_read")
    assert got[1:] == [("three",)] and "notifycenter.mark_read" not in visit(asgi, ann)[1]
    [button] = [tag for tag in visit(asgi, ann)[1].split("<button") if 'id="notifycenter-read"' in tag]
    assert 'aria-disabled="true"' in button  # still there, so the focus is not lost
