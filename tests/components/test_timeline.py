from tests.component_inputs import check_inputs, page_of
from ux_components.timeline import Timeline
from ux_compose import App


def test_inputs():
    given = {
        "groups": lambda x: {"groups": [("one", x)]},
        "value": lambda x: {"value": "two"},
        "empty": lambda x: {"items": [], "empty": x},
    }
    check_inputs(Timeline, items=lambda x: {"items": [("one", x, "Text")]}, **given)
    check_inputs(Timeline, items=lambda x: {"items": lambda: [("one", "Title", x)]}, **given)
    page = page_of(Timeline)
    assert page.count('type="radio"') == 3 and page.count(" checked") == 1 and 'role="radiogroup"' in page


def test_one_group_or_all():
    app = App.boot("timeline", strict_caps=False)
    timeline = Timeline()
    app.add(timeline)
    for key, one, two in (("two", False, True), ("one", True, False), ("", True, True)):
        app.dispatch("timeline.choose", key=key)
        page = timeline.__render__()
        assert ("Title one" in page, "Title two" in page) == (one, two)
