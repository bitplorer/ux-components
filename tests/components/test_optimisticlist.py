import threading

import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.optimisticlist import OptimisticList
from ux_compose import App, ValidationError


def _list(**inputs):
    app = App.boot("optimisticlist", strict_caps=False)
    mine = OptimisticList(**inputs)
    app.add(mine)
    return app, mine


def test_inputs():
    check_inputs(
        OptimisticList,
        lambda app, mine: app.dispatch(f"{mine.id}.add", key="one"),
        items=lambda x: {"items": [("one", x)]},
        max=lambda x: {"max": 1},
        empty=None,
        class_item=None,
    )
    app, mine = _list(empty="<i>None</i>", class_item="zz-item", on_confirm=lambda keys: None)
    assert "&lt;i&gt;None" in mine.__render__()
    app.dispatch("optimisticlist.add", key="one")
    app.dispatch("optimisticlist.confirm")
    assert "zz-item" in mine.__render__()


def test_new_lines_are_kept_or_taken_back(tmp_path, monkeypatch):
    monkeypatch.setenv("UXCOMPOSE_STATE_STORE", str(tmp_path / "state.sqlite"))
    got = []
    _app, asgi, _ = boot(OptimisticList(on_confirm=lambda keys: got.append(keys) or "Kept"))
    ada, _ = visit(asgi)
    for key in ("one", "two"):
        browser_post(asgi, ada, "optimisticlist.add", {"key": key})
    assert visit(asgi, ada)[1].count("not kept yet") == 2 and "not kept yet" not in visit(asgi)[1]
    assert "Kept" in browser_post(asgi, ada, "optimisticlist.confirm").text and got == [("one", "two")]
    browser_post(asgi, ada, "optimisticlist.add", {"key": "one"})
    browser_post(asgi, ada, "optimisticlist.rollback")
    page = visit(asgi, ada)[1]
    assert page.count("<li") == 2 and "not kept yet" not in page and got == [("one", "two")]


def test_keep_takes_also_the_line_that_was_just_added_and_take_back_only_what_its_page_showed():
    got = []
    app, mine = _list(on_confirm=got.append)
    app.dispatch("optimisticlist.add", key="one")
    app.dispatch("optimisticlist.add", key="two")
    assert "This has changed" in str(app.dispatch("optimisticlist.rollback", shown="['one']"))
    assert tuple(mine.pending) == ("one", "two")
    app.dispatch("optimisticlist.confirm")
    for action in ("confirm", "rollback"):
        assert "#optimisticlist" in str(app.dispatch(f"optimisticlist.{action}"))
    assert got == [("one", "two")] and tuple(mine.saved) == ("one", "two")


@pytest.mark.parametrize(
    "meanwhile",
    [[("add", {"key": "two"})], [("rollback", {}), ("add", {"key": "two"})]],
    ids=["one more", "taken back, then another"],
)
def test_only_what_the_app_got_counts_as_kept(meanwhile, tmp_path, monkeypatch):
    # Two workers with one store. In one worker the actions of a visitor wait for each other.
    monkeypatch.setenv("UXCOMPOSE_STATE_STORE", str(tmp_path / "state.sqlite"))
    got = []

    def on_confirm(keys):
        got.append(keys)
        for name, args in meanwhile:  # the same visitor, at the other worker
            other = threading.Thread(target=browser_post, args=(second, ada, f"optimisticlist.{name}", args))
            other.start()
            other.join(timeout=10)
            assert not other.is_alive()

    second = boot(OptimisticList(on_confirm=got.append))[1]
    first = boot(OptimisticList(on_confirm=on_confirm))[1]
    ada, _ = visit(first)
    browser_post(first, ada, "optimisticlist.add", {"key": "one"})
    assert "(not kept yet)" in visit(second, ada)[1]
    browser_post(first, ada, "optimisticlist.confirm")
    for worker in (first, second):
        page = visit(worker, ada)[1]
        assert got == [("one",)]
        assert page.count("<li") == 2 and page.count("Two (not kept yet)") == 1


def test_a_refused_line_stays_as_it_is():
    def on_confirm(keys):
        raise ValidationError("Sold out")

    app, mine = _list(on_confirm=on_confirm)
    app.dispatch("optimisticlist.add", key="one")
    with pytest.raises(ValidationError, match="Sold out"):
        app.dispatch("optimisticlist.confirm")
    assert tuple(mine.pending) == ("one",) and tuple(mine.saved) == ()


def test_without_on_confirm_nothing_looks_kept():
    app, mine = _list()
    app.dispatch("optimisticlist.add", key="one")
    assert "nothing was done" in str(app.dispatch("optimisticlist.confirm"))
    assert "not kept yet" in mine.__render__()


def test_the_list_has_a_longest_length():
    app, mine = _list(max=2, on_confirm=lambda keys: None)
    app.dispatch("optimisticlist.add", key="one")
    app.dispatch("optimisticlist.confirm")
    for _ in range(3):
        app.dispatch("optimisticlist.add", key="two")
    assert (*mine.saved, *mine.pending) == ("one", "two") and mine.__render__().count("aria-disabled=") == 2
