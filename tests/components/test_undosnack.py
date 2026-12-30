from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_components.undosnack import UndoSnack
from ux_compose import App, ValidationError


def _shop():
    """An app that keeps the items."""
    items, gone, got = {"one": "One", "two": "Two", "three": "Three"}, {}, []

    def on_remove(key):
        got.append(("remove", key))
        gone[key] = items.pop(key)

    def on_undo(key):
        got.append(("undo", key))
        items[key] = gone.pop(key)
        return "Back again"

    return {"items": lambda: list(items.items()), "on_remove": on_remove, "on_undo": on_undo}, items, got


def test_inputs():
    def removed(name):
        return lambda x: {**_shop()[0], name: x}

    check_inputs(
        UndoSnack,
        lambda app, mine: app.dispatch(f"{mine.id}.remove", key="one"),
        items=lambda x: {"items": [("two", x)]},
        empty=lambda x: {"items": [], "empty": x},
        **{name: removed(name) for name in ("removed_label", "undo_label", "class_snack", "class_undo")},
    )


def test_a_visitor_removes_one_and_takes_it_back():
    given, items, got = _shop()
    _app, asgi, _ = boot(UndoSnack(**given))
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "undosnack.remove", {"key": "two"})
    assert "Removed: Two" in visit(asgi, ada)[1] and "two" not in items
    assert "Undo" not in visit(asgi)[1]  # another visitor
    assert "Back again" in browser_post(asgi, ada, "undosnack.undo").text
    assert "Removed" not in visit(asgi, ada)[1] and got == [("remove", "two"), ("undo", "two")]


def test_the_second_press_calls_nothing():
    given, _items, got = _shop()
    _app, asgi, _ = boot(UndoSnack(**given))
    ada, page = visit(asgi)
    for action in ("undosnack.remove", "undosnack.undo"):
        got.clear()
        intent = browser_intent(page, action, {"key": "one"})
        first, second = post(asgi, ada, intent), post(asgi, ada, intent)
        assert first.json()["ok"] and second.json()["ok"] and "undosnack-item-two" in second.text  # painted again
        assert len(got) == 1
        page = visit(asgi, ada)[1]


def test_undo_takes_back_only_what_its_page_showed():
    given, items, got = _shop()
    app = App.boot("undosnack", strict_caps=False)
    app.add(UndoSnack(**given))
    app.dispatch("undosnack.remove", key="one")
    app.dispatch("undosnack.remove", key="two")
    got.clear()
    assert "This has changed" in str(app.dispatch("undosnack.undo", key="one"))
    items["two"] = "Two"  # it is there again, from somewhere else
    app.dispatch("undosnack.undo", key="two")
    assert got == []


def test_if_the_app_refuses_nothing_changes():
    def refuse(key):
        raise ValidationError("Not yours")

    app = App.boot("undosnack", strict_caps=False)
    mine = UndoSnack(on_remove=refuse, on_undo=refuse)
    app.add(mine)
    before = mine.__render__()
    assert "Not yours" in str(app.dispatch("undosnack.remove", key="one"))
    assert mine.__render__() == before and mine.gone == ""


def test_without_on_remove_it_says_that_nothing_was_done():
    app = App.boot("undosnack", strict_caps=False)
    mine = UndoSnack()
    app.add(mine)
    assert "nothing was done" in str(app.dispatch("undosnack.remove", key="one")) and mine.gone == ""
