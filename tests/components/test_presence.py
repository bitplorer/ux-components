from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.presence import Presence


def test_inputs():
    given = {"items": lambda x: {"items": [("here", x)]}, "empty": lambda x: {"people": [], "empty": x}}
    check_inputs(Presence, people=lambda x: {"people": [(x, "here")]}, value=lambda x: {"value": "away"}, **given)
    check_inputs(Presence, people=lambda x: {"people": lambda: [(x, "here")]}, value=lambda x: {"value": "away"}, **given)
    page = page_of(Presence)
    assert 'role="radiogroup"' in page and page.count(" checked") == 1 and page.count("<li") == 2


def test_others_see_what_the_app_keeps():
    status = {"Ann": "here"}
    _app, asgi, _ = boot(Presence(people=lambda: list(status.items()), on_change=lambda key: status.update(Ann=key)))
    ann, _html = visit(asgi)
    assert browser_post(asgi, ann, "presence.choose", typed={"key": "away"}).status_code == 200
    person = visit(asgi)[1].split("<li")[1]
    assert "Ann" in person and "Away" in person
