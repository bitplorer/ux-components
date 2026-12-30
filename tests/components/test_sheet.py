from tests.component_inputs import check_inputs, page_of
from ux_components.sheet import Sheet
from ux_compose import App, bind


def _open(app, component):
    app.dispatch(f"{component.id}.open_sheet", which="woods")


def test_inputs():
    check_inputs(Sheet, _open)
    assert "About woods" in page_of(Sheet, _open, title=lambda which: f"About {which}")
    assert "sheet-open" not in page_of(Sheet, trigger="")


def test_it_keeps_what_it_was_opened_for_until_it_is_closed():
    app = App.boot("sheet", strict_caps=False)
    app.add(Sheet)
    sheet = app.behavior.get("sheet")
    _open(app, sheet)
    assert (sheet.open, sheet.which) == (True, "woods")
    app.dispatch("sheet.close")
    assert (sheet.open, sheet.which) == (False, "")
    app.dispatch("sheet.open_sheet", which="w" * 201)
    assert (sheet.open, sheet.which) == (False, "")


def test_a_swipe_belongs_to_the_closing_button_only():
    assert page_of(Sheet, _open).count("swipe.right") == 1
    assert "swipe" not in page_of(Sheet)
    assert bind(Sheet(id="mine").open_sheet, which="woods")
