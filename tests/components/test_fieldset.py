from tests.component_inputs import check_inputs, page_of
from ux_components.fieldset import Fieldset
from ux_compose import App


def test_inputs():
    check_inputs(Fieldset, items=lambda x: {"items": [("one", x)]}, value=lambda x: {"value": "two"})
    assert 'aria-checked="true"' not in page_of(Fieldset, value="")


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("fieldset", strict_caps=False)
    mine = Fieldset(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    for _ in range(2):  # twice is the same as once
        assert "Now two" in str(app.dispatch("fieldset.choose", key="two"))
    assert mine.value == "two" and got == ["two", "two"]
    assert mine.__render__().count('aria-checked="true"') == 1
