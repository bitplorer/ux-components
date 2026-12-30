from tests.component_inputs import check_inputs
from ux_components.shareseat import ShareSeat
from ux_compose import App
from ux_compose.wire.caps import ops_to_wire


def test_inputs():
    check_inputs(
        ShareSeat,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": "two"},
    )


def test_it_moves_once_and_the_page_is_painted_before_the_motion():
    got = []
    app = App.boot("shareseat", strict_caps=False).use_behavior().use_motion()
    mine = ShareSeat(id="bag", on_change=lambda key: got.append(key) or f"In {key}")
    app.add(mine)
    names = [op["op"] for op in ops_to_wire(app.dispatch("bag.move", key="two"))]
    assert names.index("morph") < names.index("transition.play")
    page = mine.__render__()
    assert 'id="bag-place-0"' in page and 'id="bag-place-1"' in page  # the motion starts and ends there
    assert page.index("Move to One") < page.index("Item") < page.index("Move to Two")
    for key in ("two", "unknown"):
        assert [op["op"] for op in ops_to_wire(app.dispatch("bag.move", key=key))] == ["morph"]
    assert got == ["two"] and mine.value == "two"
    assert "In one" in str(app.dispatch("bag.move", key="one"))
