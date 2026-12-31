"""What an app gives a component serves every visitor. What a visitor does with it is their own."""
from __future__ import annotations

import threading

from tests.visitor_flow import boot, browser_post, reading, visit
from ux_compose import App, Component, MorphState, action, bind, button, current_user, div, update_with
from ux_components.badge import Badge
from ux_components.counter import Counter
from ux_components.dialog import Dialog
from ux_components.table import Table
from ux_components.tagsinput import TagsInput

WAIT_S = 30  # only a broken test gets here


def test_a_choice_is_one_visitors_and_every_paint_has_the_apps_items():
    seen = []
    _app, asgi, _ = boot(Badge(items=(("oak", "Oak"), ("ash", "Ash")), value="oak", on_change=seen.append))
    ann, _html = visit(asgi)
    after = browser_post(asgi, ann, "badge.choose", {"key": "ash"}).text
    assert "Oak" in after and "Ash" in after and seen == ["ash"]
    pressed = 'aria-pressed="true"'
    assert "Ash</button>" in visit(asgi, ann)[1].split(pressed)[1]
    assert "Oak</button>" in visit(asgi)[1].split(pressed)[1]


def test_an_unknown_key_changes_nothing():
    seen = []
    app, asgi, inst = boot(Badge(on_change=seen.append))
    ann, _html = visit(asgi)
    app.dispatch("badge.choose", key="nope")
    with reading(app, ann):
        assert inst.value == "one"
    assert seen == []


def test_each_visitor_counts_from_the_apps_start_and_not_below_the_minimum():
    seen = []
    _app, asgi, _inst = boot(Counter(value=5, step=5, on_change=seen.append))
    ann, _html = visit(asgi)
    for verb in ("inc", "dec", "dec", "dec"):
        browser_post(asgi, ann, f"counter.{verb}")
    assert seen == [10, 5, 0]  # the last press changed nothing
    assert 'role="status">0</span>' in visit(asgi, ann)[1]
    assert 'role="status">5</span>' in visit(asgi)[1]


def test_a_list_grows_and_shrinks_for_one_visitor_and_says_why_it_refuses():
    seen = []
    _app, asgi, _inst = boot(TagsInput(items=("oak",), max_items=2, on_change=seen.append))
    ann, _html = visit(asgi)
    assert "Type a name first" in browser_post(asgi, ann, "tagsinput.add", {}, {"tag": "  "}).text
    assert "Already in the list" in browser_post(asgi, ann, "tagsinput.add", {}, {"tag": "oak"}).text
    assert "Remove ash" in browser_post(asgi, ann, "tagsinput.add", {}, {"tag": "ash"}).text
    full = browser_post(asgi, ann, "tagsinput.add", {}, {"tag": "elm"})
    assert full.status_code == 422 and "No more than 2" in full.text and "elm" in full.text  # the text stays
    browser_post(asgi, ann, "tagsinput.remove", {"tag": "oak"})
    assert seen == [("oak", "ash"), ("ash",)]
    assert "Remove oak" in visit(asgi)[1] and "Remove oak" not in visit(asgi, ann)[1]


def _orders(who):
    return tuple((f"{who}-{n}", (f"{who} order {n}", str(n))) for n in (1, 2))


def test_rows_from_a_function_belong_to_the_visitor_who_asks():
    """Two paints at once: each function call answers for the visitor of its own thread."""
    at_once, seen = threading.Barrier(2, timeout=WAIT_S), {}

    def mine():
        at_once.wait()
        return _orders(threading.current_thread().name)

    _app, _asgi, inst = boot(Table(rows=mine))

    def paint():
        seen[threading.current_thread().name] = str(inst.render())

    both = [threading.Thread(target=paint, name=name) for name in ("ann", "bob")]
    [t.start() for t in both]
    [t.join() for t in both]
    assert "ann order 1" in seen["ann"] and "bob order" not in seen["ann"]
    assert "bob order 1" in seen["bob"] and "ann order" not in seen["bob"]


def test_archive_gets_only_keys_that_are_in_this_visitors_rows_now():
    rows, gone = list(_orders("ann")), []

    def archive(keys):
        gone.extend(keys)
        rows[:] = [row for row in rows if row[0] not in keys]

    app, asgi, inst = boot(Table(rows=lambda: tuple(rows), on_archive=archive))
    ann, _html = visit(asgi)
    for key in ("ann-1", "ann-2"):
        browser_post(asgi, ann, "table.select_row", {"key": key})
    del rows[0]  # someone else took it
    with reading(app, ann):
        inst.archive(shown="['ann-1', 'ann-2']")
        assert gone == [] and len(inst.selected) == 2  # the page showed two
        inst.archive(shown="['ann-2']")
        assert gone == ["ann-2"] and tuple(inst.selected) == ()
    assert "Nothing here" in visit(asgi, ann)[1]


def test_without_an_app_function_nothing_is_done_and_the_visitor_is_told():
    app = App.boot("offline", strict_caps=False)
    app.add(Dialog, Table)
    app.dispatch("dialog.ask", id="7")
    assert "Not set up yet" in str(app.dispatch("dialog.confirm", id="7"))
    assert app.behavior.get("dialog").open  # it does not look done
    app.dispatch("table.select_all")
    assert "Not set up yet" in str(app.dispatch("table.archive", shown="['one', 'three', 'two']"))
    assert len(app.behavior.get("table").selected) == 3


def test_the_title_and_the_confirm_get_the_target_of_this_visitor():
    done = []
    names = {"7": "Oak board", "8": "Linen shirt"}
    app, asgi, inst = boot(Dialog(title=lambda id: f"Delete {names.get(id, 'it')}?", on_confirm=done.append))
    ann, _html = visit(asgi)
    bob, _html = visit(asgi)
    for who, id in ((ann, "7"), (bob, "8")):
        with reading(app, who):
            inst.ask(id=id)
    assert "Delete Oak board?" in visit(asgi, ann)[1]
    assert "Delete Linen shirt?" in visit(asgi, bob)[1]
    with reading(app, ann):
        inst.confirm(id="7")
    assert done == ["7"]
    assert "<dialog" not in visit(asgi, ann)[1] and "<dialog" in visit(asgi, bob)[1]


def test_another_process_paints_what_was_asked_with_the_apps_inputs(tmp_path, monkeypatch):
    """serve dev: one process runs the action, another one paints the page. They share the state store only."""
    monkeypatch.setenv("UX_CHANNEL_STATE_FILE", str(tmp_path / "state.sqlite"))
    monkeypatch.delenv("REDIS_URL", raising=False)

    def process():
        return boot(Dialog(title=lambda id: f"Delete {id or 'nothing'}?", on_confirm=lambda id: f"Deleted {id}"))

    app, asgi, inst = process()
    ann, _html = visit(asgi)
    with reading(app, ann):
        inst.ask(id="oak-02")
    app, asgi, _inst = process()
    assert "Delete oak-02?" in visit(asgi, ann)[1]
    assert "Deleted oak-02" in browser_post(asgi, ann, "dialog.confirm").text
    assert "<dialog" not in visit(asgi)[1]  # another visitor


def test_a_component_as_the_body_of_a_dialog_keeps_a_state_for_each_visitor():
    class Seen(Component):
        id = "seen"
        count = MorphState(0)

        def render(self):
            return div(f"seen {self.count} as {current_user()}", button("+", **bind(self.more)), id=self.id)

        @action(caps=())
        def more(self):
            self.count += 1
            return update_with(self)

    app, asgi, _ = boot(Dialog(title="Panel", body=Seen(), confirm_label=""))
    app.add(Seen)
    ann, _html = visit(asgi)
    bob, _html = visit(asgi)
    for who in (ann, bob):
        browser_post(asgi, who, "dialog.ask")
    browser_post(asgi, ann, "seen.more")
    assert "seen 1" in visit(asgi, ann)[1]
    page = visit(asgi, bob)[1]
    assert "seen 0" in page
    assert "dialog.confirm" not in page and "aria-describedby" not in page
