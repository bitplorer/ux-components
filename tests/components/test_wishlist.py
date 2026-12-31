from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.wishlist import Wishlist
from ux_compose import App


def test_inputs():
    check_inputs(
        Wishlist,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": ["two"]},
        empty=lambda x: {"items": [], "empty": x},
    )


def test_a_visitor_saves_two_and_takes_one_out(tmp_path, monkeypatch):
    monkeypatch.setenv("UX_CHANNEL_STATE_FILE", str(tmp_path / "state.sqlite"))
    got = []
    _app, asgi, _ = boot(Wishlist(on_change=lambda key, on: got.append((key, on)) or f"{key} {on}"))
    ada, _ = visit(asgi)
    for key, on in (("two", True), ("one", True), ("two", False)):
        assert f"{key} {on}" in browser_post(asgi, ada, "wishlist.save", {"key": key}).text
    page = visit(asgi, ada)[1]
    assert got == [("two", True), ("one", True), ("two", False)]
    assert page.count('aria-pressed="true"') == 1 and "♥" in page
    assert "♥" not in visit(asgi)[1]  # another visitor


def test_an_old_page_does_not_turn_it_around():
    got = []
    app = App.boot("wishlist", strict_caps=False)
    mine = Wishlist(value=["one"], on_change=lambda *given: got.append(given))
    app.add(mine)
    for given in ({"key": "one", "on": True}, {"key": "two", "on": False}, {"key": "unknown", "on": True}):
        assert "#wishlist" in str(app.dispatch("wishlist.save", **given))
    assert got == [] and tuple(mine.value) == ("one",)


def test_a_button_is_named_by_its_item():
    page = page_of(Wishlist, id="mine")
    assert 'aria-labelledby="mine-save-one mine-item-one"' in page
    assert 'id="mine-save-one"' in page and 'id="mine-item-one"' in page


def test_items_may_be_a_function():
    rows = [("one", "One")]
    app = App.boot("wishlist", strict_caps=False)
    mine = Wishlist(items=lambda: rows)
    app.add(mine)
    app.dispatch("wishlist.save", key="one")
    rows[:] = [("two", "Two")]
    assert "Two" in mine.__render__() and 'aria-pressed="true"' not in mine.__render__()
