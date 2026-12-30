import re

import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_components.inlineedit import InlineEdit
from ux_compose import App, ValidationError


def _open(app, component):
    app.dispatch("inlineedit.show")


def test_inputs():
    field = dict.fromkeys(("submit_label", "cancel_label", "maximum", "class_form", "class_label", "class_input", "class_button"))
    check_inputs(InlineEdit, **field)
    check_inputs(InlineEdit, _open, edit_label=None, class_text=None, maximum=lambda x: {"maximum": 7})


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def test_the_button_becomes_the_field_and_back():
    got = []
    app = _app(InlineEdit(value="Old", label="Name", on_save=lambda text: got.append(text) or "Kept"))
    edit = app.behavior.get("inlineedit")
    assert re.search(r'<button[^>]* id="inlineedit-text"[^>]*>', edit.__render__())
    assert 'aria-label="Edit: Name"' in edit.__render__()
    app.dispatch("inlineedit.show")
    assert re.search(r'<input[^>]* id="inlineedit-text"[^>]*>', edit.__render__())  # the same id: the focus goes there
    assert "Kept" in str(app.dispatch("inlineedit.save", text=" New ", was="Old"))
    app.dispatch("inlineedit.save", text="Late")  # the field is closed now
    assert got == ["New"] and ">New<" in edit.__render__()


def test_what_does_not_fit_or_is_empty_is_said_at_the_field():
    app = _app(InlineEdit(maximum=5, on_save=lambda text: None))
    app.dispatch("inlineedit.show")
    for text in ("  ", "abcdef"):
        assert _refused(app, "inlineedit.save", text=text, was="Text").fields == {"text": "Write 1 to 5 characters."}
    assert app.behavior.get("inlineedit").open


def test_cancel_keeps_the_old_text_and_without_the_app_nothing_is_saved():
    app = _app(InlineEdit)
    app.dispatch("inlineedit.show")
    assert "nothing was saved" in str(_refused(app, "inlineedit.save", text="New", was="Text"))
    app.dispatch("inlineedit.show", on=False)
    assert ">Text<" in app.behavior.get("inlineedit").__render__()


def test_a_later_visit_shows_what_the_app_kept():
    kept = {"text": "Start"}
    _app, asgi, _ = boot(InlineEdit(value=lambda: kept["text"], on_save=lambda text: kept.update(text=text)))
    ada, page = visit(asgi)
    assert "Start" in page
    browser_post(asgi, ada, "inlineedit.show")
    browser_post(asgi, ada, "inlineedit.save", typed={"text": "zz-kept"})
    assert kept["text"] == "zz-kept"
    kept["text"] = "zz-newer"  # from her other device
    for page in (visit(asgi, ada)[1], visit(asgi)[1]):
        assert "zz-newer" in page and "zz-kept" not in page


def test_a_text_that_changed_while_the_field_was_open_is_not_replaced_unseen():
    kept = {"text": "Start"}
    _app, asgi, _ = boot(InlineEdit(value=lambda: kept["text"], on_save=lambda text: kept.update(text=text)))
    ada, _ = visit(asgi)
    old = browser_post(asgi, ada, "inlineedit.show").json()["ops"][0]["html"]
    kept["text"] = "zz-newer"
    for mine in ("x" * 201, "zz-mine"):  # it hears of the change first, also when its own text is too long
        refused = post(asgi, ada, browser_intent(old, "inlineedit.save", typed={"text": mine}))
        assert refused.status_code == 422 and "It is now: zz-newer" in refused.text and kept["text"] == "zz-newer"
    assert browser_post(asgi, ada, "inlineedit.save", typed={"text": "zz-mine"}).status_code == 200  # now it was seen
    assert kept["text"] == "zz-mine"
