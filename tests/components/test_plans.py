from tests.component_inputs import check_inputs, page_of
from ux_components.plans import Plans
from ux_compose import App


def test_inputs():
    value = {"value": lambda x: {"value": "two"}}
    check_inputs(Plans, items=lambda x: {"items": [("one", x, "", ())]}, **value)
    check_inputs(Plans, items=lambda x: {"items": [("one", "", x, ())]}, **value)
    check_inputs(Plans, items=lambda x: {"items": [("one", "", "", [x])]}, **value)
    page = page_of(Plans, value="two")
    assert page.count('role="radiogroup"') == 1 and page.count('role="radio"') == 3


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("plans", strict_caps=False)
    component = Plans(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(component)
    assert "Now two" in str(app.dispatch("plans.choose", key="two"))
    assert (component.value, got) == ("two", ["two"])
    assert component.__render__().count('aria-checked="true"') == 1
