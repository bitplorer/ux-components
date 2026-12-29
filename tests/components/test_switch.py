from tests.component_inputs import check_inputs
from ux_components.switch import Switch
from ux_compose import App


def test_inputs():
    check_inputs(Switch, value=lambda x: {"value": True})


def test_on_change_gets_how_it_is_now():
    got = []
    app = App.boot("switch", strict_caps=False)
    switch = Switch(on_change=lambda value: got.append(value) or "Kept")
    app.add(switch)
    assert "Kept" in str(app.dispatch("switch.flip"))
    app.dispatch("switch.flip")
    assert got == [True, False] and switch.value is False
