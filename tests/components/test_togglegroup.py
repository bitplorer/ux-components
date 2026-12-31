from tests.component_inputs import check_inputs, page_of
from ux_components.togglegroup import ToggleGroup
from ux_compose import App


def test_inputs():
    check_inputs(
        ToggleGroup,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": "two"},
        disabled=lambda x: {"disabled": ["two"]},
    )
    page = page_of(ToggleGroup, value="two")
    assert page.count('role="radiogroup"') == 1 and page.count('type="radio"') == 3
    assert page.count(" checked") == 1


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("togglegroup", strict_caps=False)
    component = ToggleGroup(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(component)
    assert "Now two" in str(app.dispatch("togglegroup.choose", key="two"))
    assert (component.value, got) == ("two", ["two"])
