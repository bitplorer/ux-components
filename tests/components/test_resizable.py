import pytest

from tests.component_inputs import check_inputs, page_of
from ux_components.resizable import Resizable
from ux_compose import App


def test_inputs():
    check_inputs(Resizable, items=lambda x: {"items": [("one", x, "grid-cols-[1fr_3fr]")]}, value=lambda x: {"value": "end"})


def test_the_choice_sets_the_widths_and_a_choice_that_is_gone_is_the_first():
    assert "grid-cols-[1fr_2fr]" in page_of(Resizable, value="end")
    assert "grid-cols-[1fr_1fr]" in page_of(Resizable, value="gone")
    assert "grid-cols-[1fr_1fr]" in page_of(Resizable, items=())


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("resizable", strict_caps=False)
    mine = Resizable(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    assert "Now start" in str(app.dispatch("resizable.choose", key="start"))
    for old_page in ("start", "unknown"):  # nothing to do: it paints, and the app hears nothing
        assert 'id="resizable"' in str(app.dispatch("resizable.choose", key=old_page))
    assert mine.value == "start" and got == ["start"]
    assert mine.__render__().count(' checked="checked"') == 1


def test_the_choices_are_a_named_group():
    page = page_of(Resizable)
    assert 'role="radiogroup"' in page and 'aria-label="Widths"' in page and page.count('type="radio"') == 3


@pytest.mark.parametrize("widths", ["1fr 3fr", "60%", 60])
def test_widths_that_are_no_class_are_refused(widths):
    with pytest.raises(ValueError, match=r"the widths of 'one' are .*grid-cols-\[3fr_1fr\]"):
        page_of(Resizable, items=[("one", "One", widths)])
