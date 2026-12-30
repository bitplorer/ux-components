from tests.component_inputs import check_inputs, page_of
from ux_components.pricingsection import PricingSection
from ux_compose import App


def test_inputs():
    given = {"value": lambda x: {"value": "two"}, "rows": lambda x: {"rows": [(x, ("Yes", "No", "No"))]}}
    check_inputs(PricingSection, items=lambda x: {"items": [("one", "One", x)]}, **given)
    page = page_of(PricingSection)
    assert page.count('scope="col"') == 3 and page.count('scope="row"') == 3 and 'aria-label="Choose One"' in page
    given["rows"] = lambda x: {"rows": [("What", (x, "No", "No"))]}
    check_inputs(PricingSection, items=lambda x: {"items": [("one", "One", x)]}, **given)


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("pricingsection", strict_caps=False)
    component = PricingSection(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(component)
    assert "Now two" in str(app.dispatch("pricingsection.choose", key="two"))
    assert (component.value, got) == ("two", ["two"])
    assert component.__render__().count('aria-pressed="true"') == 1
