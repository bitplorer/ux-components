import re

import pytest

from tests.component_inputs import check_inputs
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
    assert "Kept" in str(app.dispatch("inlineedit.save", text=" New "))
    app.dispatch("inlineedit.save", text="Late")  # the field is closed now
    assert got == ["New"] and ">New<" in edit.__render__()


def test_what_does_not_fit_or_is_empty_is_said_at_the_field():
    app = _app(InlineEdit(maximum=5, on_save=lambda text: None))
    app.dispatch("inlineedit.show")
    for text in ("  ", "abcdef"):
        assert _refused(app, "inlineedit.save", text=text).fields == {"text": "Write 1 to 5 characters."}
    assert app.behavior.get("inlineedit").open


def test_cancel_keeps_the_old_text_and_without_the_app_nothing_is_saved():
    app = _app(InlineEdit)
    app.dispatch("inlineedit.show")
    assert "nothing was saved" in str(_refused(app, "inlineedit.save", text="New"))
    app.dispatch("inlineedit.show", on=False)
    assert ">Text<" in app.behavior.get("inlineedit").__render__()
