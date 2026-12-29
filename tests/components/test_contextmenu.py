from tests.component_inputs import check_inputs, page_of
from ux_components.contextmenu import ContextMenu
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.open_menu")


def test_inputs():
    check_inputs(ContextMenu, _open, items=lambda x: {"items": [("one", x)]})


def test_only_the_button_takes_a_long_press():
    assert page_of(ContextMenu, _open).count("longpress") == 1


def test_on_run_gets_a_known_key_and_without_it_nothing_is_done():
    got = []
    app = App.boot("contextmenu", strict_caps=False)
    mine = ContextMenu(id="mine", on_run=lambda key: got.append(key) or "Done")
    app.add(mine, ContextMenu)
    _open(app, mine)
    app.dispatch("mine.run", key="unknown")
    assert got == []
    assert "Done" in str(app.dispatch("mine.run", key="two"))
    assert got == ["two"] and not mine.open
    assert "nothing was done" in str(app.dispatch("contextmenu.run", key="two"))
