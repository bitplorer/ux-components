from tests.component_inputs import check_inputs, page_of
from ux_components.rating import Rating
from ux_compose import App


def test_inputs():
    check_inputs(Rating, items=lambda x: {"items": [("one", x)]}, value=lambda x: {"value": "two"})
    page = page_of(Rating, value="four")
    assert (page.count("★"), page.count("☆"), page.count('aria-checked="true"')) == (4, 1, 1)
    assert page.count('role="radiogroup"') == 1 and page.count('role="radio"') == 5
    assert page_of(Rating).count("☆") == 5


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("rating", strict_caps=False)
    component = Rating(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(component)
    assert "Now four" in str(app.dispatch("rating.choose", key="four"))
    assert (component.value, got) == ("four", ["four"])
