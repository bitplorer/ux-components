import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.limitednote import LimitedNote
from ux_compose import App, ValidationError


def _over(app, component):
    app.dispatch("limitednote.count", text="x" * 81)


def _saved(app, component):
    component.on_save = lambda text: None
    app.dispatch("limitednote.save", text="Hello")


def test_inputs():
    check_inputs(LimitedNote, over_label=None, saved_label=None, maximum=lambda x: {"maximum": 7})
    check_inputs(LimitedNote, _over, value=None, left_label=None, saved_label=None, maximum=None)
    check_inputs(LimitedNote, _saved, value=None, over_label=None, maximum=None)


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def test_it_counts_what_is_left():
    app = _app(LimitedNote(value="abc", maximum=5))
    note = app.behavior.get("limitednote")
    assert "Characters left: 2" in note.__render__()
    app.dispatch("limitednote.count", text="abcdefg")
    page = note.__render__()
    assert "Characters too many: 2" in page and 'data-over="1"' in page


def test_the_app_gets_only_a_text_that_fits_and_each_text_once():
    got = []
    app = _app(LimitedNote(maximum=5, on_save=lambda text: got.append(text) or "Kept"))
    note = app.behavior.get("limitednote")
    app.dispatch("limitednote.count", text="abcdefg")
    assert _refused(app, "limitednote.save", text="abcdefg").fields == {"text": "Write at most 5 characters."}
    assert "Kept" in str(app.dispatch("limitednote.save", text="abc"))
    app.dispatch("limitednote.save", text="abc")
    assert got == ["abc"] and "Saved" in note.__render__()
    app.dispatch("limitednote.count", text="abcd")
    assert "Saved" not in note.__render__()
    assert "nothing was saved" in str(_refused(_app(LimitedNote), "limitednote.save", text="abc"))


def test_a_later_visit_shows_what_the_app_kept():
    kept = {"text": "Start"}
    _app, asgi, _ = boot(LimitedNote(value=lambda: kept["text"], on_save=lambda text: kept.update(text=text)))
    ada, page = visit(asgi)
    assert "Start" in page
    browser_post(asgi, ada, "limitednote.count", typed={"text": "zz-kept"})
    assert "zz-kept" in visit(asgi, ada)[1] and kept["text"] == "Start"
    browser_post(asgi, ada, "limitednote.save", typed={"text": "zz-kept"})
    assert kept["text"] == "zz-kept"
    kept["text"] = "zz-newer"  # from her other device
    for page in (visit(asgi, ada)[1], visit(asgi)[1]):
        assert "zz-newer" in page and "zz-kept" not in page


def test_a_saved_text_paints_the_error_before_it_away():
    kept = {"text": ""}
    _app, asgi, _ = boot(LimitedNote(value=lambda: kept["text"], maximum=5, on_save=lambda text: kept.update(text=text)))
    ada, _ = visit(asgi)
    for text, status in (("one", 200), ("too long", 422), ("two", 200)):
        answer = browser_post(asgi, ada, "limitednote.save", typed={"text": text})
        assert answer.status_code == status
    (op,) = answer.json()["ops"]
    assert "Saved" in op["html"] and "Write at most" not in op["html"]


def test_a_refused_text_is_counted_and_not_called_saved():
    """Without the script nothing counts before the save."""
    app = _app(LimitedNote(maximum=5, on_save=lambda text: None))
    app.dispatch("limitednote.save", text="good")
    _refused(app, "limitednote.save", text="too long")
    page = app.behavior.get("limitednote").__render__()
    assert "Characters too many: 3" in page and "Saved" not in page
