from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import browser_intent
from ux_components.dialog import Dialog
from ux_compose import App, p


def _open(app, component):
    app.dispatch(f"{component.id}.ask", id="7")


def test_inputs():
    check_inputs(Dialog, _open, alert=lambda x: {"alert": True})
    assert "About 7" in page_of(Dialog, _open, title=lambda id: f"About {id}")


def test_on_confirm_gets_what_was_asked_and_without_it_nothing_is_done():
    got = []
    app = App.boot("dialog", strict_caps=False)
    ask_delete = Dialog(id="ask_delete", on_confirm=lambda id: got.append(id) or "Deleted")
    app.add(ask_delete, Dialog)
    _open(app, ask_delete)
    assert "Deleted" in str(app.dispatch("ask_delete.confirm", id="7")) and got == ["7"] and not ask_delete.open
    app.dispatch("dialog.ask", id="7")
    assert "nothing was done" in str(app.dispatch("dialog.confirm", id="7"))


def test_a_button_confirms_only_what_its_page_asked_about():
    got = []
    app = App.boot("dialog", strict_caps=False)
    dialog = Dialog(on_confirm=got.append)
    app.add(dialog)
    pages = []
    for id in ("7", "8"):
        app.dispatch("dialog.ask", id=id)
        pages.append(browser_intent(dialog.__render__(), "dialog.confirm")["args"])
    old, new = pages
    answer = str(app.dispatch("dialog.confirm", **old))
    assert "This has changed" in answer and "dialog-panel" in answer and got == []
    app.dispatch("dialog.confirm", **new)
    assert got == ["8"]
    assert "data-open=" in str(app.dispatch("dialog.confirm", **new)) and got == ["8"]  # the old page gets a paint


def test_a_closed_dialog_confirms_nothing():
    got = []
    app = App.boot("dialog", strict_caps=False)
    app.add(Dialog(on_confirm=got.append))
    app.dispatch("dialog.confirm", id="")
    app.dispatch("dialog.confirm", id="7")
    assert got == []


def test_an_alert_waits_for_an_answer():
    page = page_of(Dialog, _open, alert=True, body=p("The board is gone."))
    assert 'role="alertdialog"' in page and 'aria-describedby="dialog-desc"' in page
    assert "closedby" not in page  # a click outside is no answer
    assert "autofocus" in page_of(Dialog, _open, alert=True, confirm_label="")
    page = page_of(Dialog, _open)
    assert "alertdialog" not in page and 'closedby="any"' in page


def test_a_too_long_id_is_refused():
    app = App.boot("dialog", strict_caps=False)
    app.add(Dialog)
    app.dispatch("dialog.ask", id="7" * 201)
    assert not app.behavior.get("dialog").open


def test_it_moves_when_it_opens_and_closes_and_not_when_it_is_open_already():
    app = App.boot("dialog", strict_caps=False)
    app.add(Dialog(on_confirm=lambda id: None))
    assert "dialog-open" in str(app.dispatch("dialog.ask", id="7")[1:])
    assert app.dispatch("dialog.ask", id="8")[1:] == []
    assert "dialog-panel-close" in str(app.dispatch("dialog.cancel")[1:])
    app.dispatch("dialog.ask", id="7")
    assert "dialog-panel-close" in str(app.dispatch("dialog.confirm", id="7")[1:])
