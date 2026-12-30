from tests.component_inputs import check_inputs, page_of
from ux_components.badge import Badge
from ux_compose import App


def test_inputs():
    check_inputs(Badge, items=lambda x: {"items": [("one", x)]}, value=lambda x: {"value": "two"})
    assert "<button" not in page_of(Badge, items=[])


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("badge", strict_caps=False)
    badge = Badge(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(badge)
    assert "Now two" in str(app.dispatch("badge.choose", key="two"))
    app.dispatch("badge.choose", key="unknown")
    assert (badge.value, got) == ("two", ["two"])
