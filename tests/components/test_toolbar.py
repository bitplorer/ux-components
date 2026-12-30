from tests.component_inputs import check_inputs, page_of
from ux_components.toolbar import Toolbar
from ux_compose import App


def test_inputs():
    check_inputs(
        Toolbar,
        items=lambda x: {"items": [("Group", [("one", x)])]},
    )


def test_the_groups_have_names_and_a_line_between_them():
    page = page_of(Toolbar)
    assert page.count('role="group"') == 2 and page.count('role="separator"') == 1
    assert 'aria-label="First group"' in page


def test_on_run_gets_the_key_and_without_it_nothing_is_done():
    got = []
    app = App.boot("toolbar", strict_caps=False)
    app.add(Toolbar(id="mine", on_run=lambda key: got.append(key) or "Done"), Toolbar)
    assert "Done" in str(app.dispatch("mine.run", key="three"))
    assert got == ["three"]
    assert "nothing was done" in str(app.dispatch("toolbar.run", key="three"))


def test_it_is_a_named_toolbar():
    page = page_of(Toolbar)
    assert 'role="toolbar"' in page and 'aria-label="Tools"' in page
