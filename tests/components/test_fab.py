from tests.component_inputs import check_inputs
from ux_components.fab import Fab
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(Fab, _open, items=lambda x: {"items": [("one", x)]})


def test_on_run_gets_a_known_key_and_without_it_nothing_is_done():
    got = []
    app = App.boot("fab", strict_caps=False)
    mine = Fab(id="mine", on_run=lambda key: got.append(key) or "Done")
    app.add(mine, Fab)
    _open(app, mine)
    app.dispatch("mine.run", key="unknown")
    assert got == []
    assert "Done" in str(app.dispatch("mine.run", key="two"))
    assert got == ["two"] and not mine.open
    assert "nothing was done" in str(app.dispatch("fab.run", key="two"))
