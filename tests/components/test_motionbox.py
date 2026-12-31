import pytest

from tests.component_inputs import check_inputs, page_of
from ux_components.motionbox import MotionBox
from ux_compose import App
from ux_compose.wire.caps import ops_to_wire


def _box(**inputs):
    app = App.boot("box", strict_caps=False).use_behavior().use_motion()
    box = MotionBox(**inputs)
    app.add(box)
    return app, box


def _show(app, key):
    return ops_to_wire(app.dispatch("motionbox.show", key=key))


def test_inputs():
    check_inputs(MotionBox, items=lambda x: {"items": [("one", x)]}, value=lambda x: {"value": "two"}, motion=None)


def test_it_shows_one_content_and_the_first_for_a_key_that_is_gone():
    assert "The second" not in page_of(MotionBox) and "The first" in page_of(MotionBox)
    assert "The first" in page_of(MotionBox, value="gone")
    assert page_of(MotionBox, items=())
    assert 'aria-live="polite"' in page_of(MotionBox)


def test_a_change_is_painted_first_and_moves_then():
    app, box = _box()
    names = [op["op"] for op in _show(app, "two")]
    assert names.index("morph") < names.index("transition.play")
    assert box.value == "two"


def test_nothing_moves_without_a_change_and_the_app_hears_only_changes():
    got = []
    app, box = _box(on_change=lambda key: got.append(key) or f"Now {key}")
    assert "Now two" in str(_show(app, "two"))
    for old_page in ("two", "unknown"):
        assert [op["op"] for op in _show(app, old_page)] == ["morph"]
    assert box.value == "two" and got == ["two"]


def test_nothing_moves_for_who_wants_less_motion():
    app, _ = _box()
    (play,) = [op for op in _show(app, "two") if op["op"] == "transition.play"]
    assert "skip" in str(play)


def test_it_slides_from_the_side_where_the_content_stands_on_a_page_of_each_direction():
    app, _ = _box(motion="slide")

    def sides(key):
        (play,) = [op for op in _show(app, key) if op["op"] == "transition.play"]
        return {track["target"][-5:]: track["recipe"]["from"]["x"] for track in play["plan"]["root"]["children"]}

    assert sides("two") == {"(ltr)": 24, "(rtl)": -24}
    assert sides("one") == {"(ltr)": -24, "(rtl)": 24}


def test_another_motion_is_refused():
    with pytest.raises(ValueError, match="motion is 'spin', not 'fade'"):
        page_of(MotionBox, motion="spin")
