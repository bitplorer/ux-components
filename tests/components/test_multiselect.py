from tests.component_inputs import check_inputs, page_of
from ux_components.multiselect import MultiSelect
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    check_inputs(
        MultiSelect,
        _open,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": ["two"]},
        none_label=lambda x: {"value": ["one", "two", "three"], "none_label": x},
    )
    page = page_of(MultiSelect, _open)
    assert 'for="multiselect-trigger"' in page and 'id="multiselect-trigger"' in page
    assert 'role="listbox"' in page and page.count('role="option"') == 3


def test_on_change_gets_all_chosen_keys_in_the_order_of_the_items():
    got = []
    app = App.boot("multiselect", strict_caps=False)
    app.add(MultiSelect(value=["three"], on_change=lambda keys: got.append(keys) or "Kept"))
    assert "Kept" in str(app.dispatch("multiselect.choose", key="one"))
    app.dispatch("multiselect.choose", key="three", on=False)
    app.dispatch("multiselect.choose_all")
    app.dispatch("multiselect.choose_all", on=False)
    assert got == [("one", "three"), ("one",), ("one", "two", "three"), ()]
