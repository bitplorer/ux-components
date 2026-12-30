import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, send_form, visit, without_script
from ux_components.autosave import Autosave
from ux_compose import App, ValidationError


def _save(app, component):
    component.on_save = lambda text: None
    app.dispatch("autosave.save", text="Hello")


def test_inputs():
    check_inputs(Autosave, saved_label=None, maximum=None)
    check_inputs(Autosave, _save, value=None, maximum=None)


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def test_a_text_is_saved_once_and_only_when_it_fits():
    got = []
    app = _app(Autosave(maximum=5, on_save=lambda text: got.append(text) or "Kept"))
    assert "Kept" in str(app.dispatch("autosave.save", text="Hello"))
    app.dispatch("autosave.save", text="Hello")
    assert _refused(app, "autosave.save", text="Hello!").fields == {"text": "Write at most 5 characters."}
    app.dispatch("autosave.save", text="")  # an empty text is a text too
    assert got == ["Hello", ""]


def test_it_says_saved_only_when_the_app_saved_it():
    app = _app(Autosave)
    assert "nothing was saved" in str(_refused(app, "autosave.save", text="Hello"))
    assert "Saved" not in app.behavior.get("autosave").__render__()


def test_the_browser_saves_with_and_without_the_script():
    _app, asgi, _ = boot(Autosave(on_save=lambda text: None))
    ada, page = visit(asgi)
    assert 'data-channel-on="input delay:800"' in page and "Saved" not in page
    assert browser_post(asgi, ada, "autosave.save", typed={"text": "zz-mine"}).status_code == 200
    page = visit(asgi, ada)[1]
    assert "zz-mine" in page and "Saved" in page
    assert "zz-mine" not in visit(asgi)[1]
    client = without_script(Autosave(on_save=lambda text: None))
    send_form(client, client.get("/").text, "autosave.save", text="zz-mine")
    assert "zz-mine" in client.get("/").text


def test_a_later_visit_shows_what_the_app_kept():
    kept = {"text": "Start"}
    _app, asgi, _ = boot(Autosave(value=lambda: kept["text"], on_save=lambda text: kept.update(text=text)))
    ada, page = visit(asgi)
    assert "Start" in page
    browser_post(asgi, ada, "autosave.save", typed={"text": "zz-kept"})
    assert kept["text"] == "zz-kept"
    kept["text"] = "zz-newer"  # from her other device
    for page in (visit(asgi, ada)[1], visit(asgi)[1]):
        assert "zz-newer" in page and "zz-kept" not in page


def test_a_saved_text_paints_the_error_before_it_away():
    kept = {"text": ""}
    _app, asgi, _ = boot(Autosave(value=lambda: kept["text"], maximum=5, on_save=lambda text: kept.update(text=text)))
    ada, _ = visit(asgi)
    for text, status in (("one", 200), ("too long", 422), ("two", 200)):
        answer = browser_post(asgi, ada, "autosave.save", typed={"text": text})
        assert answer.status_code == status
    (op,) = answer.json()["ops"]
    assert "Saved" in op["html"] and "Write at most" not in op["html"]
