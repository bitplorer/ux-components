from tests.component_inputs import check_inputs, page_of
from ux_components.menubar import Menubar
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.open_menu", key="one")


def test_inputs():
    check_inputs(Menubar, _open, items=lambda x: {"items": [("one", x, [("first", x)])]})


def test_one_menu_is_open_and_its_button_names_it():
    page = page_of(Menubar, lambda app, bar: (_open(app, bar), app.dispatch("menubar.open_menu", key="two")))
    assert page.count('role="menu"') == 1 and page.count('aria-expanded="true"') == 1
    assert 'aria-labelledby="menubar-item-two"' in page and "Third" in page and "First" not in page


def test_the_button_of_an_open_menu_closes_only_that_one():
    app = App.boot("menubar", strict_caps=False)
    bar = Menubar()
    app.add(bar)
    _open(app, bar)
    app.dispatch("menubar.open_menu", key="two", on=False)  # an old page
    assert bar.open == "one"
    for _ in range(2):
        app.dispatch("menubar.open_menu", key="one", on=False)
        assert bar.open == ""


def test_on_run_gets_the_menu_and_its_item_and_without_it_nothing_is_done():
    got = []
    app = App.boot("menubar", strict_caps=False)
    mine = Menubar(id="mine", on_run=lambda menu, item: got.append((menu, item)) or "Done")
    app.add(mine, Menubar)
    _open(app, mine)
    app.dispatch("mine.run", menu="one", item="third")  # an item of the other menu
    old_page = app.dispatch("mine.run", menu="two", item="third")  # this menu is not open
    assert got == [] and "aria-expanded" in str(old_page)
    assert "Done" in str(app.dispatch("mine.run", menu="one", item="second"))
    assert got == [("one", "second")] and not mine.open
    _open(app, app.behavior.get("menubar"))
    assert "nothing was done" in str(app.dispatch("menubar.run", menu="one", item="second"))
