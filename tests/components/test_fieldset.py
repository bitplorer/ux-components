from tests.component_inputs import check_inputs, page_of
from ux_components.fieldset import Fieldset
from ux_compose import App


def test_inputs():
    check_inputs(Fieldset, items=lambda x: {"items": [("one", x)]}, value=lambda x: {"value": "two"}, disabled=lambda x: {"disabled": ("two",)})
    assert ' checked=' not in page_of(Fieldset, value="")


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("fieldset", strict_caps=False)
    mine = Fieldset(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    assert "Now two" in str(app.dispatch("fieldset.choose", key="two"))
    for old_page in ("two", "unknown"):  # nothing to do: it paints, and the app hears nothing
        assert 'id="fieldset"' in str(app.dispatch("fieldset.choose", key=old_page))
    assert mine.value == "two" and got == ["two"]
    assert mine.__render__().count(' checked="checked"') == 1


def test_the_group_is_named_by_its_legend():
    page = page_of(Fieldset)
    assert 'role="radiogroup"' in page and page.count('type="radio"') == 3
    assert 'aria-labelledby="fieldset-label"' in page and 'id="fieldset-label"' in page
