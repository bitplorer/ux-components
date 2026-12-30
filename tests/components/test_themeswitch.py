from tests.component_inputs import check_inputs, page_of
from ux_components.themeswitch import ThemeSwitch
from ux_compose import App


def test_inputs():
    check_inputs(ThemeSwitch, items=lambda x: {"items": [("dark", x, "")]}, value=lambda x: {"value": "dark"})
    check_inputs(ThemeSwitch, items=lambda x: {"items": [("dark", "", x)]}, value=lambda x: {"value": "dark"})
    page = page_of(ThemeSwitch, value="dark")
    assert 'data-theme="dark"' in page
    assert page.count('role="radiogroup"') == 1 and page.count('role="radio"') == 3


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("themeswitch", strict_caps=False)
    component = ThemeSwitch(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(component)
    assert "Now dark" in str(app.dispatch("themeswitch.choose", key="dark"))
    assert (component.value, got) == ("dark", ["dark"])
