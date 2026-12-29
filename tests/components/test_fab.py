from tests.component_inputs import check_inputs
from ux_components.fab import Fab
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(Fab, _open, items=lambda x: {"items": [("one", x)]})


def test_on_run_runs_while_the_menu_is_open_and_without_it_nothing_is_done():
    got = []
    app = App.boot("fab", strict_caps=False)
    mine = Fab(id="mine", on_run=lambda key: got.append(key) or "Done")
    app.add(mine, Fab)
    old_page = app.dispatch("mine.run", key="two")
    assert got == [] and "aria-expanded" in str(old_page)
    _open(app, mine)
    assert "Done" in str(app.dispatch("mine.run", key="two"))
    assert got == ["two"] and not mine.open
    _open(app, app.behavior.get("fab"))
    assert "nothing was done" in str(app.dispatch("fab.run", key="two"))
