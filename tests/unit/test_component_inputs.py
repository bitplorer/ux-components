"""The inputs of a component: named, each with a plain default, each replaceable by the app."""
from __future__ import annotations

import ast
import importlib
import inspect
import re

import pytest

from ux_components.catalog import CATALOG, PORTS
from ux_components.counter import Counter
from ux_components.tagsinput import TagsInput
from ux_compose import App, bind, button, p


def _class(meta):
    return getattr(importlib.import_module(meta["module"]), meta["name"])


ALL = [_class(meta) for stem, meta in sorted({**CATALOG, **PORTS}.items())]
# ux-compose docs/plans/2026-12-30-explicit-inputs.md: every batch makes this list longer, until it is ALL.
DONE = [cls for cls in ALL if cls.__name__ in {"Badge", "Counter", "Dialog", "Table", "TagsInput"}]
each = pytest.mark.parametrize("cls", DONE, ids=lambda cls: cls.__name__)
INPUTS = [(cls, name) for cls in DONE for name in inspect.signature(cls).parameters]
each_input = pytest.mark.parametrize(("cls", "name"), INPUTS, ids=[f"{cls.__name__}.{name}" for cls, name in INPUTS])


def _html(cls, **inputs):
    """The page with everything open that can be open."""
    app = App.boot("inputs", strict_caps=False)
    app.add(cls(**inputs))
    if hasattr(cls, "open"):
        app.dispatch(f"{cls.id}.ask")
    return app.behavior.get(cls.id).__render__()


def _immutable(value):
    if isinstance(value, tuple):
        return all(map(_immutable, value))
    return value is None or isinstance(value, (str, int, float, bool))


def test_all_five_are_checked():
    assert len(DONE) == 5


@each
def test_it_paints_with_no_input(cls):
    html = _html(cls)
    assert re.match(rf'<div [^>]*\bid="{cls.id}"', html)
    assert "data-ux-placeholder" not in html


@each_input
def test_the_default_is_in_the_signature_and_cannot_be_changed_by_a_page(cls, name):
    param = inspect.signature(cls).parameters[name]
    assert param.kind in (param.POSITIONAL_OR_KEYWORD, param.KEYWORD_ONLY)
    assert param.default is not param.empty and _immutable(param.default)
    assert param.annotation is not param.empty


@each_input
def test_an_app_can_replace_each_input(cls, name):
    default = inspect.signature(cls).parameters[name].default
    if name == "attrs":
        assert 'data-mine="zz-mine"' in _html(cls, attrs={"data_mine": "zz-mine"})
    elif name == "empty":
        assert "zz-mine" in _html(cls, **{"items" if cls is TagsInput else "rows": (), "empty": "zz-mine"})
    elif name in ("value", "sort"):  # one of the keys
        assert _html(cls, **{name: 7 if cls is Counter else "two" if name == "value" else "name"}) != _html(cls)
    elif isinstance(default, str):
        assert "zz-mine" in _html(cls, **{name: "zz-mine"})
    elif isinstance(default, tuple):
        assert _html(cls, **{name: ()}) != _html(cls)  # an empty list stays empty
        assert getattr(cls(**{name: ()}), name) == ()
    else:
        mine = object()
        assert getattr(cls(**{name: mine}), name) is mine


@each
def test_a_wrong_name_fails_as_in_any_call(cls):
    with pytest.raises(TypeError, match="unexpected keyword argument 'itmes'"):
        cls(itmes=())
    with pytest.raises(TypeError, match="unexpected keyword argument 'shell'"):
        cls().render(shell=False)


@each
def test_an_attribute_that_the_component_sets_itself_is_refused(cls):
    with pytest.raises(TypeError, match="multiple values for keyword argument 'id'"):
        _html(cls, attrs={"id": "other"})


SHOWN = [(cls, name) for cls, name in INPUTS if "Content" in str(inspect.signature(cls).parameters[name].annotation)]


@pytest.mark.parametrize(("cls", "name"), SHOWN, ids=[f"{cls.__name__}.{name}" for cls, name in SHOWN])
def test_text_is_escaped_and_tags_are_tags(cls, name):
    def given(content):
        return {
            "items": {"items": (("one", content),)},
            "columns": {"columns": (("name", content),), "rows": ()},
            "rows": {"rows": (("one", (content, "1")),)},
            "empty": {"items" if cls is TagsInput else "rows": (), "empty": content},
        }.get(name, {name: content})

    text = _html(cls, **given("<i>zz</i>"))
    assert "<i>" not in text and "&lt;i&gt;zz&lt;/i&gt;" in text
    assert re.search(r'<p class="mine">\s*zz\s*</p>', _html(cls, **given(p("zz", className="mine"))))


@each
def test_the_file_has_one_import_from_compose_and_none_from_its_parts(cls):
    tree = ast.parse(inspect.getsource(inspect.getmodule(cls)))
    modules = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    assert modules.count("ux_compose") == 1
    assert not [m for m in modules if m.startswith(("ux_dom", "ux_behavior", "ux_motion", "ux_compose."))]


@each
def test_its_buttons_name_the_method(cls):
    """``bind(self.choose)``: a wrong name fails when the page is painted, not when it is clicked."""
    calls = [node for node in ast.walk(ast.parse(inspect.getsource(inspect.getmodule(cls)))) if isinstance(node, ast.Call)]
    names = {getattr(call.func, "id", getattr(call.func, "attr", "")) for call in calls}
    assert not names & {"control", "act", "ui"}
    bound = [call.args[0] for call in calls if getattr(call.func, "id", "") == "bind"]
    assert bound and all(isinstance(arg, ast.Attribute) for arg in bound)


@each
def test_an_action_of_it_can_be_wired_from_elsewhere(cls):
    mine = type("Mine", (cls,), {"id": "mine"})
    first = {"Badge": "choose", "Counter": "inc", "Dialog": "ask", "Table": "toggle_all", "TagsInput": "add"}[cls.__name__]
    assert 'data-channel-action="mine.' in str(button("x", **bind(getattr(mine(), first))))
