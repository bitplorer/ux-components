import pytest

from tests.component_inputs import check_inputs, page_of
from ux_behavior import AuthorityError
from ux_components.actionsheet import ActionSheet
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.open_sheet")


def test_inputs():
    check_inputs(ActionSheet, _open, items=lambda x: {"items": [("one", x)]})
    page = page_of(ActionSheet, _open, trigger="", archive_label="")
    assert "actionsheet-open" not in page and "actionsheet.archive" not in page


def test_on_pick_and_on_archive_do_the_work_and_without_them_nothing_is_done():
    got = []
    app = App.boot("actionsheet", strict_caps=False)
    mine = ActionSheet(id="mine", on_pick=lambda key: got.append(key) or "Picked", on_archive=lambda: got.append("old"))
    app.add(mine, ActionSheet)
    for old_page in (app.dispatch("mine.archive"), app.dispatch("mine.pick", key="two")):
        assert got == [] and "data-open" in str(old_page)
    _open(app, mine)
    assert "Picked" in str(app.dispatch("mine.pick", key="two")) and not mine.open
    _open(app, mine)
    app.dispatch("mine.archive")
    assert got == ["two", "old"] and not mine.open
    for name, args in (("pick", {"key": "two"}), ("archive", {})):
        _open(app, app.behavior.get("actionsheet"))
        assert "nothing was done" in str(app.dispatch(f"actionsheet.{name}", **args))


def test_archive_needs_its_right():
    app = App.boot("actionsheet")
    app.add(ActionSheet)
    with pytest.raises(AuthorityError):
        app.dispatch("actionsheet.archive")


def test_the_swipe_is_on_the_handle_and_the_closing_button_and_the_first_action_has_the_focus():
    page = page_of(ActionSheet, _open)
    assert (page.count("swipe.down"), page.count("swipe.vertical"), page.count("autofocus=")) == (2, 1, 1)
    assert "swipe" not in page_of(ActionSheet)
