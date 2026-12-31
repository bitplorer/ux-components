from tests.component_inputs import check_inputs, page_of
from ux_components.contextmenu import ContextMenu
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.open_menu")


def test_inputs():
    check_inputs(
        ContextMenu,
        _open,
        items=lambda x: {"items": [("one", x)]},
        disabled=lambda x: {"disabled": ["two"]},
        small=lambda x: {"small": True},
    )
    small = page_of(ContextMenu, small=True, trigger="⋯", label="More of this row")
    assert 'aria-label="More of this row"' in small


def test_only_the_button_takes_a_long_press():
    assert page_of(ContextMenu, _open).count("longpress") == 1


def test_on_run_runs_while_the_menu_is_open_and_without_it_nothing_is_done():
    got = []
    app = App.boot("contextmenu", strict_caps=False)
    mine = ContextMenu(id="mine", on_run=lambda key: got.append(key) or "Done")
    app.add(mine, ContextMenu)
    old_page = app.dispatch("mine.run", key="two")
    assert got == [] and "aria-expanded" in str(old_page)
    _open(app, mine)
    assert "Done" in str(app.dispatch("mine.run", key="two"))
    assert got == ["two"] and not mine.open
    _open(app, app.behavior.get("contextmenu"))
    assert "nothing was done" in str(app.dispatch("contextmenu.run", key="two"))
