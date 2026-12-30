"""A visitor clicks again before the first click is done: both count, in the order of the clicks."""

import threading

from tests.visitor_flow import boot, browser_post, visit
from ux_components.optimisticlist import OptimisticList
from ux_components.tagsinput import TagsInput
from ux_components.undosnack import UndoSnack

WAIT_S = 30  # only decides when a hang fails


class _Slow:
    """The callback of the app. It holds the first click until the second one is there."""

    def __init__(self, work=lambda value: None):
        self.work, self.got = work, []
        self.inside, self.go = threading.Event(), threading.Event()

    def __call__(self, value):
        self.got.append(value)
        if len(self.got) == 1:
            self.inside.set()
            assert self.go.wait(WAIT_S)
        return self.work(value)


def _click_twice(component, slow, first, second, before=()):
    """The page after click ``first``, and click ``second`` while the app still works on it."""
    _app, asgi, _ = boot(component)
    ada, _page = visit(asgi)
    answers = []

    def click(name, sealed, typed=None):
        answers.append(browser_post(asgi, ada, f"{component.id}.{name}", sealed, typed).status_code)

    for step in before:
        click(*step)
    threads = [threading.Thread(target=click, args=step) for step in (first, second)]
    threads[0].start()
    assert slow.inside.wait(WAIT_S)
    threads[1].start()
    threads[1].join(0.5)  # it has to wait: if not, it ends here, and the first click saves over it
    slow.go.set()
    for thread in threads:
        thread.join(WAIT_S)
        assert not thread.is_alive()
    assert set(answers) == {200}
    return visit(asgi, ada)[1]


def test_tags_a_name_added_during_a_remove():
    slow = _Slow()
    page = _click_twice(TagsInput(on_change=slow), slow, ("remove", {"tag": "One"}), ("add", {}, {"tag": "Four"}))
    assert slow.got == [("Two", "Three"), ("Two", "Three", "Four")]
    assert "Remove Four" in page and "Remove One" not in page


def test_undo_stays_for_an_item_removed_during_an_undo():
    items = {"one": "One", "two": "Two", "three": "Three"}
    slow = _Slow(lambda key: items.update(one="One"))
    snack = UndoSnack(items=lambda: list(items.items()), on_remove=lambda key: items.pop(key) and None, on_undo=slow)
    page = _click_twice(
        snack, slow, ("undo", {"key": "one"}), ("remove", {"key": "two"}), before=[("remove", {"key": "one"})]
    )
    assert slow.got == ["one"] and set(items) == {"one", "three"}
    assert "Removed: Two" in page


def test_a_line_added_while_the_app_keeps_the_others_is_not_kept_yet():
    slow = _Slow()
    page = _click_twice(
        OptimisticList(on_confirm=slow), slow, ("confirm", {}), ("add", {"key": "two"}), before=[("add", {"key": "one"})]
    )
    assert slow.got == [("one",)]
    assert page.count("<li") == 2 and page.count("Two (not kept yet)") == 1
