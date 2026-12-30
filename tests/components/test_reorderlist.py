import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, page_controls, visit
from ux_components.reorderlist import ReorderList
from ux_compose import App


def test_inputs():
    check_inputs(ReorderList, items=lambda x: {"items": [("one", x)]})


def _order(page):
    return sorted(("One", "Two", "Three"), key=page.index)


def test_each_press_moves_one_place(tmp_path, monkeypatch):
    monkeypatch.setenv("UXCOMPOSE_STATE_STORE", str(tmp_path / "state.sqlite"))
    got = []
    _app, asgi, _ = boot(ReorderList(on_change=lambda keys: got.append(keys) or "Moved"))
    ada, _ = visit(asgi)

    def press(way, key):
        """What the button with this id sends."""
        page = visit(asgi, ada)[1]
        tag = page.rindex("<button", 0, page.index(f'id="reorderlist-{way}-{key}"'))
        before = page[:tag].count("data-channel-action")
        return browser_post(asgi, ada, "reorderlist.move", page_controls(page)[before]["sealed"])

    assert "Moved" in press("down", "one").text and _order(visit(asgi, ada)[1]) == ["Two", "One", "Three"]
    press("down", "one")
    assert _order(visit(asgi, ada)[1]) == ["Two", "Three", "One"]
    press("up", "three")
    assert _order(visit(asgi, ada)[1]) == ["Three", "Two", "One"]
    assert got == [("two", "one", "three"), ("two", "three", "one"), ("three", "two", "one")]
    assert _order(visit(asgi)[1]) == ["One", "Two", "Three"]  # another visitor


@pytest.mark.parametrize(
    "given", [{"key": "zz", "before": "one"}, {"key": "two", "before": "zz"}, {"key": "one", "before": "one"},
              {"key": "one", "before": "two"}, {"key": "three", "before": ""}]
)
def test_a_move_that_changes_nothing_calls_nothing(given):
    got = []
    app = App.boot("reorderlist", strict_caps=False)
    app.add(ReorderList(on_change=got.append))
    assert "#reorderlist" in str(app.dispatch("reorderlist.move", **given)) and got == []


def test_the_buttons_at_the_ends_stay_and_send_nothing():
    page = page_of(ReorderList)
    assert page.count("<button") == 6 and page.count('aria-disabled="true"') == 2
    assert len(page_controls(page)) == 4
    assert 'aria-labelledby="reorderlist-up-two reorderlist-item-two"' in page


def test_an_item_can_be_new_or_gone_after_a_move():
    rows = [("one", "One"), ("two", "Two")]
    app = App.boot("reorderlist", strict_caps=False)
    mine = ReorderList(items=lambda: rows)
    app.add(mine)
    app.dispatch("reorderlist.move", key="two", before="one")
    rows[:] = [("one", "One"), ("three", "Three")]
    page = mine.__render__()
    assert page.index("One") < page.index("Three") and "Two" not in page
