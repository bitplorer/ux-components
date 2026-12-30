from tests.component_inputs import check_inputs, page_of
from ux_components.select import Select
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    value = {"value": lambda x: {"value": "two"}}
    value["class_group"] = lambda x: {"items": [("one", "One", "Group")], "class_group": x}
    check_inputs(Select, _open, items=lambda x: {"items": [("one", x)]}, **value)
    check_inputs(Select, _open, items=lambda x: {"items": [("one", "One", x)]}, **value)
    page = page_of(Select, _open)
    assert 'for="select-trigger"' in page and 'id="select-trigger"' in page
    assert 'role="listbox"' in page and page.count('role="option"') == 3


def test_items_of_one_group_stand_under_its_name():
    page = page_of(Select, _open, items=[("oak", "Oak", "Wood"), ("ash", "Ash", "Wood"), ("clay", "Clay")])
    assert page.count('role="group"') == 1 and page.count("Wood") == 1 and page.count('role="option"') == 3


def test_a_choice_is_kept_shown_and_closes_the_list():
    got = []
    app = App.boot("select", strict_caps=False)
    select = Select(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(select)
    _open(app, select)
    assert "Now two" in str(app.dispatch("select.choose", key="two"))
    page = select.__render__()
    assert got == ["two"] and 'role="listbox"' not in page and "Two" in page
