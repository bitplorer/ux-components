from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.shopview import ShopView
from ux_compose import App
from ux_compose.wire.caps import ops_to_wire


def test_inputs():
    check_inputs(
        ShopView,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": "two"},
        body=lambda x: {"value": "one", "body": x},
        back_label=lambda x: {"value": "one", "back_label": x},
        empty=lambda x: {"items": [], "empty": x},
        class_body=lambda x: {"value": "one", "class_body": x},
        class_button=lambda x: {"value": "one", "class_button": x},
    )


def test_open_one_and_go_back():
    asked, rows = [], [("a", "Ada"), ("b", "Bo")]
    app = App.boot("shopview", strict_caps=False).use_behavior().use_motion()
    mine = ShopView(items=lambda: rows, title="People", body=lambda key: asked.append(key) or f"About {key}")
    app.add(mine)
    assert "People" in mine.__render__() and asked == []
    names = [op["op"] for op in ops_to_wire(app.dispatch("shopview.show", key="b"))]
    assert names.index("morph") < names.index("transition.play")
    page = mine.__render__()
    assert "About b" in page and "Bo" in page and "Ada" not in page and set(asked) == {"b"}
    rows.pop()  # gone in the meantime
    asked.clear()
    assert "People" in mine.__render__() and asked == []
    rows.append(("b", "Bo"))
    app.dispatch("shopview.show", key="")
    assert "People" in mine.__render__()


def test_an_unknown_key_or_the_open_one_only_paints():
    app = App.boot("shopview", strict_caps=False).use_behavior().use_motion()
    mine = ShopView(value="one")
    app.add(mine)
    for key in ("one", "unknown"):
        assert [op["op"] for op in ops_to_wire(app.dispatch("shopview.show", key=key))] == ["morph"]
    assert mine.value == "one"

def test_what_is_open_is_of_one_visitor():
    _app, asgi, _ = boot(ShopView(body=lambda key: f"About {key}"))
    ann, _page = visit(asgi)
    assert browser_post(asgi, ann, "shopview.show", {"key": "two"}).status_code == 200
    assert "About two" in visit(asgi, ann)[1]  # also after a reload
    assert "About" not in visit(asgi)[1]
