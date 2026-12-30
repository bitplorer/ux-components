from tests.component_inputs import check_inputs, page_of
from ux_components.switch import Switch
from ux_compose import App


def test_inputs():
    check_inputs(
        Switch,
        value=lambda x: {"value": True},
        disabled=lambda x: {"disabled": True},
        class_hint=lambda x: {"hint": "Line", "classes": {"hint": x}},
    )
    page = page_of(Switch)
    assert 'role="switch"' in page and 'for="switch-button"' in page and 'id="switch-button"' in page


def test_the_line_says_how_it_is_and_belongs_to_the_button():
    app = App.boot("switch", strict_caps=False)
    switch = Switch(hint=lambda on: "No mail at night" if on else "Mail at any time")
    app.add(switch)
    page = switch.__render__()
    assert "Mail at any time" in page and 'aria-describedby="switch-hint"' in page and 'id="switch-hint"' in page
    app.dispatch("switch.turn")
    assert "No mail at night" in switch.__render__()
    assert "aria-describedby" not in page_of(Switch)


def test_a_disabled_one_is_not_turned_also_from_an_old_page():
    got, locked = [], []
    app = App.boot("switch", strict_caps=False)
    switch = Switch(disabled=lambda: bool(locked), on_change=got.append)
    app.add(switch)
    assert "switch.turn" in switch.__render__()
    locked.append(1)
    app.dispatch("switch.turn")
    page = switch.__render__()
    assert got == [] and switch.value is False and 'aria-disabled="true"' in page and "switch.turn" not in page


def test_on_change_gets_how_it_is_now():
    got = []
    app = App.boot("switch", strict_caps=False)
    switch = Switch(on_change=lambda value: got.append(value) or "Kept")
    app.add(switch)
    assert "Kept" in str(app.dispatch("switch.turn"))
    app.dispatch("switch.turn", on=False)
    assert got == [True, False] and switch.value is False
