from tests.component_inputs import check_inputs, page_of
from ux_components.dropdown import Dropdown
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    check_inputs(
        Dropdown,
        _open,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": "two"},
        disabled=lambda x: {"disabled": ["two"]},
    )
    assert ">Pick<" in page_of(Dropdown, value="", label="Pick").replace("\n", "").replace(" ", "")


def test_a_choice_closes_the_list_and_on_change_gets_its_key():
    got = []
    app = App.boot("dropdown", strict_caps=False)
    dropdown = Dropdown(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(dropdown)
    _open(app, dropdown)
    assert "Now two" in str(app.dispatch("dropdown.choose", key="two"))
    assert (dropdown.value, dropdown.open) == ("two", False)
    app.dispatch("dropdown.choose", key="unknown")
    assert (dropdown.value, got) == ("two", ["two"])
    _open(app, dropdown)
    app.dispatch("dropdown.choose", key="two")  # it is chosen already: the list closes, and the app hears nothing
    assert (dropdown.open, got) == (False, ["two"])
