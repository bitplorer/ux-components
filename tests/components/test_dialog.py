from tests.component_inputs import check_inputs, page_of
from ux_components.dialog import Dialog
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.ask", id="7")


def test_inputs():
    check_inputs(Dialog, _open)
    assert "About 7" in page_of(Dialog, _open, title=lambda id: f"About {id}")


def test_on_confirm_gets_what_was_asked_and_without_it_nothing_is_done():
    got = []
    app = App.boot("dialog", strict_caps=False)
    ask_delete = Dialog(id="ask_delete", on_confirm=lambda id: got.append(id) or "Deleted")
    app.add(ask_delete, Dialog)
    _open(app, ask_delete)
    assert "Deleted" in str(app.dispatch("ask_delete.confirm")) and got == ["7"] and not ask_delete.open
    assert "nothing was done" in str(app.dispatch("dialog.confirm"))
