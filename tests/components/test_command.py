import re

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.command import Command
from ux_components.dialog import Dialog
from ux_compose import App, sign_out


def _open(app, component):
    app.dispatch("command.show")


def _nothing(app, component):
    app.dispatch("command.show")
    app.dispatch("command.search", q="zzz")


def test_inputs():
    check_inputs(Command, _open, items=lambda x: {"items": (("one", x),)}, empty=None)
    check_inputs(Command, _nothing, items=None)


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


def test_a_command_opens_another_component_in_the_same_answer():
    basket = Dialog(id="basket", title="Your basket")
    app, _command = _app(items=(("basket", "Open the basket"),), on_run=lambda key: basket.ask())
    app.add(basket)
    assert "<dialog" not in str(app.dispatch("command.run", key="basket"))  # closed, so nothing runs
    app.dispatch("command.show")
    answer = str(app.dispatch("command.run", key="basket"))
    assert "Your basket" in answer and 'id="command-panel"' not in answer and "notify" not in answer


def test_a_command_signs_out():
    _app, asgi, _ = boot(Command(on_run=lambda key: sign_out()))
    ann, _page = visit(asgi)
    browser_post(asgi, ann, "command.show")
    answer = browser_post(asgi, ann, "command.take", typed={"q": "one"})
    assert answer.status_code == 200 and answer.json()["ok"] is True
    assert "<dialog" not in visit(asgi, ann)[1]


def test_enter_runs_the_first_command_for_the_text_that_was_sent():
    got = []
    _app, asgi, _ = boot(Command(on_run=got.append))
    ann, _page = visit(asgi)
    browser_post(asgi, ann, "command.show")
    for nothing in ("", " ", "zzz"):
        browser_post(asgi, ann, "command.take", typed={"q": nothing})
    assert got == [] and "Nothing found" in visit(asgi, ann)[1]
    browser_post(asgi, ann, "command.search", typed={"q": "t"})  # Two, Three
    page = visit(asgi, ann)[1]
    assert re.search(r'aria-selected="true"[^>]*>\s*<span>Two', page) and page.count('aria-selected="true"') == 1
    browser_post(asgi, ann, "command.take", typed={"q": "thr"})
    assert got == ["three"] and "<dialog" not in visit(asgi, ann)[1]


def test_a_hit_in_the_name_comes_before_a_hit_in_the_hint():
    got = []
    app, command = _app(items=[("archive", "Archive", "Moves open items away"), ("open", "Open")], on_run=got.append)
    app.dispatch("command.show")
    app.dispatch("command.search", q="open")
    page = command.__render__()
    assert page.index("<span>Open") < page.index("<span>Archive")
    app.dispatch("command.take", q="open")
    assert got == ["open"]


def test_a_visitor_runs_only_what_is_there_for_him_now():
    got, mine = [], [("one", "One"), ("two", "Two")]
    app, command = _app(items=lambda: mine, on_run=got.append)
    app.dispatch("command.show")
    page = command.__render__()
    assert page.count('role="option"') == 2 and 'aria-controls="command-list"' in page
    assert re.search(r'<div[^>]*data-channel-keys[^>]*id="command-list"[^>]*role="listbox"', page)
    mine.pop()
    app.dispatch("command.run", key="two")  # a page from before
    assert got == [] and "Two" not in command.__render__()


def test_without_the_app_it_says_that_nothing_was_done():
    app, _ = _app()
    app.dispatch("command.show")
    assert "nothing was done" in str(app.dispatch("command.run", key="one"))
