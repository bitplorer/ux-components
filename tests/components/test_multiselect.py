from tests.component_inputs import check_inputs
from ux_components.multiselect import MultiSelect
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.toggle_open")


def test_inputs():
    check_inputs(
        MultiSelect,
        _open,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": ["two"]},
        none_label=lambda x: {"value": ["one", "two", "three"], "none_label": x},
    )


def test_on_change_gets_all_chosen_keys_in_the_order_of_the_items():
    got = []
    app = App.boot("multiselect", strict_caps=False)
    app.add(MultiSelect(value=["three"], on_change=lambda keys: got.append(keys) or "Kept"))
    assert "Kept" in str(app.dispatch("multiselect.toggle", key="one"))
    app.dispatch("multiselect.toggle", key="three")
    app.dispatch("multiselect.toggle_all")
    app.dispatch("multiselect.toggle_all")
    assert got == [("one", "three"), ("one",), ("one", "two", "three"), ()]
