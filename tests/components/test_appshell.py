from tests.component_inputs import check_inputs, page_of
from ux_components.appshell import AppShell
from ux_compose import App


def _fold(app, component):
    app.dispatch(f"{component.id}.fold")


def test_inputs():
    check_inputs(
        AppShell,
        items=lambda x: {"items": [("one", "One", x)]},
        value=lambda x: {"value": "two"},
        unfold_label=None,
    )
    assert "Open it" in page_of(AppShell, _fold, unfold_label="Open it")


def test_a_hidden_list_leaves_the_region():
    page = page_of(AppShell, _fold)
    assert "The first region" in page and "appshell.go" not in page
    assert 'aria-expanded="false"' in page and 'aria-controls="appshell-list"' in page and 'id="appshell-list"' in page


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("appshell", strict_caps=False)
    mine = AppShell(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    assert "Now two" in str(app.dispatch("appshell.go", key="two"))
    for old_page in ("two", "unknown"):  # nothing to do: it paints, and the app hears nothing
        assert 'id="appshell"' in str(app.dispatch("appshell.go", key=old_page))
    assert mine.value == "two" and got == ["two"]
    assert mine.__render__().count('aria-current="true"') == 1


def test_the_button_folds_and_unfolds_and_twice_is_the_same_as_once():
    app = App.boot("appshell", strict_caps=False)
    mine = AppShell()
    app.add(mine)
    for folded in (True, True, False, False):
        assert 'id="appshell"' in str(app.dispatch("appshell.fold", on=folded))
        assert mine.folded == folded and ("Unfold" in mine.__render__() or "Show the list" in mine.__render__()) == folded
