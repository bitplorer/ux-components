from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.comparetray import CompareTray
from ux_compose import App


def test_inputs():
    check_inputs(
        CompareTray,
        items=lambda x: {"items": [("one", "One", x)], "value": ["one"]},
        value=lambda x: {"value": ["two"]},
        max=lambda x: {"max": 2},
        clear_label=lambda x: {"value": ["one"], "clear_label": x},
        class_tray=lambda x: {"value": ["one"], "class_tray": x},
        class_card=lambda x: {"value": ["one"], "class_card": x},
    )


def test_a_visitor_chooses_in_the_order_of_the_clicks_and_clears(tmp_path, monkeypatch):
    monkeypatch.setenv("UXCOMPOSE_STATE_STORE", str(tmp_path / "state.sqlite"))
    got = []
    _app, asgi, _ = boot(CompareTray(on_change=lambda keys: got.append(keys) or f"{len(keys)} now"))
    ada, page = visit(asgi)
    assert "Nothing chosen yet" in page and "Details" not in page
    browser_post(asgi, ada, "comparetray.choose", {"key": "two"})
    assert "2 now" in browser_post(asgi, ada, "comparetray.choose", {"key": "one"}).text
    page = visit(asgi, ada)[1]
    assert "2 / 3" in page and page.index("Details two") < page.index("Details one")
    assert "Details" not in visit(asgi)[1]  # another visitor
    browser_post(asgi, ada, "comparetray.choose", {"key": "two"})
    browser_post(asgi, ada, "comparetray.clear")
    assert got == [("two",), ("two", "one"), ("one",), ()]
    assert "Nothing chosen yet" in visit(asgi, ada)[1]


def test_a_full_tray_takes_no_more_and_an_old_page_changes_nothing():
    got = []
    app = App.boot("comparetray", strict_caps=False)
    mine = CompareTray(value=["one", "two"], max=2, on_change=got.append)
    app.add(mine)
    assert mine.__render__().count("aria-disabled=") == 1  # only the third
    for given in ({"key": "three"}, {"key": "one"}, {"key": "three", "on": False}, {"key": "unknown"}):
        assert "#comparetray" in str(app.dispatch("comparetray.choose", **given))
    assert got == [] and tuple(mine.value) == ("one", "two")


def test_an_item_that_is_gone_makes_room():
    rows = [("one", "One", "1"), ("two", "Two", "2")]
    app = App.boot("comparetray", strict_caps=False)
    mine = CompareTray(items=lambda: rows, value=["one"], max=1)
    app.add(mine)
    rows.pop(0)
    app.dispatch("comparetray.choose", key="two")
    assert tuple(mine.value) == ("two",)
