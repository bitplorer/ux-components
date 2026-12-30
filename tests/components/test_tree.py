from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.tree import Tree
from ux_compose import App

DEEP = [("a", "", "Aa"), ("b", "a", "Bb"), ("c", "b", "Cc"), ("d", "", "Dd"), ("x", "y", "Xx"), ("y", "x", "Yy")]


def test_inputs():
    given = {"value": lambda x: {"value": "one"}, "open": lambda x: {"open": ()}}
    check_inputs(Tree, items=lambda x: {"items": [("one", "", x)]}, **given)
    check_inputs(Tree, items=lambda x: {"items": lambda: [("one", "", x)]}, **given)


def test_a_list_in_a_list():
    page = page_of(Tree, items=DEEP, open=["a", "b"])
    assert page.count("<ul") == 3 and page.count('aria-expanded="true"') == 2
    assert 'aria-controls="tree-in-a"' in page and 'id="tree-in-a"' in page
    assert "Cc" in page and "Xx" not in page  # x and y are only in each other
    page = page_of(Tree, items=DEEP, open=["b"])
    assert "Bb" not in page and 'aria-expanded="false"' in page


def test_opening_and_choosing():
    got = []
    app = App.boot("tree", strict_caps=False)
    tree = Tree(items=DEEP, open=(), on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(tree)
    app.dispatch("tree.show", key="a")
    app.dispatch("tree.show", key="a")
    app.dispatch("tree.show", key="d")  # nothing is in it
    assert tuple(tree.open) == ("a",)
    assert "Now b" in str(app.dispatch("tree.choose", key="b"))
    app.dispatch("tree.show", key="a", on=False)
    assert tuple(tree.open) == () and tree.value == "b" and got == ["b"]


def test_each_visitor_opens_their_own():
    _app, asgi, _ = boot(Tree(items=DEEP, open=()))
    ann, _html = visit(asgi)
    assert browser_post(asgi, ann, "tree.show", {"key": "a", "on": True}).status_code == 200
    assert browser_post(asgi, ann, "tree.show", {"key": "b", "on": True}).status_code == 200
    assert "Cc" in visit(asgi, ann)[1] and "Bb" not in visit(asgi)[1]
