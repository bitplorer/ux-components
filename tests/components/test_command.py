import re

from tests.component_inputs import check_inputs
from ux_components.command import Command
from ux_compose import App


def _open(app, component):
    app.dispatch("command.show")


def _nothing(app, component):
    app.dispatch("command.show")
    app.dispatch("command.search", q="zzz")


def test_inputs():
    check_inputs(Command, _open, items=lambda x: {"items": (("one", x),)}, empty=None, class_hint=lambda x: {"items": (("one", "One", "Hint"),), "classes": {"hint": x}})
    check_inputs(Command, _nothing, items=None, class_items=None, class_item=None, class_hint=None)


def _app(**inputs):
    app = App.boot("one", strict_caps=False)
    app.add(Command(**inputs))
    return app, app.behavior.get("command")


def test_it_finds_a_command_by_its_text_and_its_hint():
    app, command = _app(items=(("desk", "Open the desk", "Place"), ("bill", "Write a bill", "Money")))
    app.dispatch("command.search", q="bill")  # closed
    app.dispatch("command.show")
    assert command.query == ""
    for text in ("BILL", "money"):
        app.dispatch("command.search", q=text)
        assert "Write a bill" in command.__render__() and "Open the desk" not in command.__render__()


def test_a_command_runs_once_while_the_panel_is_open():
    got = []
    app, command = _app(on_run=lambda key: got.append(key) or "Good")
    app.dispatch("command.run", key="one")
    app.dispatch("command.show")
    app.dispatch("command.run", key="nine")
    assert got == []
    assert "Good" in str(app.dispatch("command.run", key="one"))
    app.dispatch("command.run", key="one")
    assert got == ["one"] and "<dialog" not in command.__render__()


def test_a_visitor_runs_only_what_is_there_for_him_now():
    got, mine = [], [("one", "One"), ("two", "Two")]
    app, command = _app(items=lambda: mine, on_run=got.append)
    app.dispatch("command.show")
    page = command.__render__()
    assert page.count('role="menuitem"') == 2 and re.search(r'<div[^>]*data-channel-keys[^>]*role="menu"', page)
    mine.pop()
    app.dispatch("command.run", key="two")  # a page from before
    assert got == [] and "Two" not in command.__render__()


def test_without_the_app_it_says_that_nothing_was_done():
    app, _ = _app()
    app.dispatch("command.show")
    assert "nothing was done" in str(app.dispatch("command.run", key="one"))
