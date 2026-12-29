"""The style of CONTRIBUTING.md, for every component that is not in ``tests/to_convert.txt`` any more."""
from __future__ import annotations

import ast
import importlib
import inspect
import re
from pathlib import Path

import pytest

import ux_components
from tests.component_inputs import TODO, check_inputs, page_of
from ux_behavior.action import ActionMethod
from ux_compose import App, Component, Content, ValidationError, div, raw

ROOT = Path(ux_components.__file__).parent
STEMS = sorted({path.stem for path in ROOT.glob("*.py")} - {"__init__", "_ports", "catalog", "overlay"})
DONE = [stem for stem in STEMS if stem not in TODO]
OLD = {"control", "act", "ui", "field", "status", "mark_dirty", "optional_plan", "arrange_slots", "wrap_in_card", "build_heading"}
each = pytest.mark.parametrize("stem", DONE)


def _class(stem):
    module = importlib.import_module(f"ux_components.{stem}")
    (cls,) = [c for c in vars(module).values()
              if isinstance(c, type) and issubclass(c, Component) and c.__module__ == module.__name__]
    return cls


def _tree(stem):
    return ast.parse((ROOT / f"{stem}.py").read_text(encoding="utf-8"))


type Rows = tuple[Content, ...]


class Unescaped(Component):
    def __init__(self, title: Content = "Title", *, id: str = "") -> None:
        super().__init__(id=id)
        self.title = title

    def render(self):
        return div(raw(str(self.title)), id=self.id)


class UnescapedRows(Component):
    def __init__(self, rows: Rows = ("One",), *, id: str = "") -> None:
        super().__init__(id=id)
        self.rows = rows

    def render(self):
        return div(raw(str(self.rows[0])), id=self.id)


@pytest.mark.parametrize(("cls", "given"), [(Unescaped, {}), (UnescapedRows, {"rows": lambda x: {"rows": (x,)}})])
def test_check_inputs_finds_a_text_that_is_not_escaped(cls, given):
    with pytest.raises(AssertionError, match="a text is not escaped"):
        check_inputs(cls, **given)


def test_the_list_only_gets_shorter():
    assert len(TODO) == len(set(TODO)) and set(TODO) <= set(STEMS)
    assert len(TODO) <= 129


@each
def test_it_uses_none_of_the_old_forms(stem):
    tree = _tree(stem)
    froms = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    assert froms.count("ux_compose") == 1
    assert not [m for m in froms if m.startswith(("ux_dom", "ux_behavior", "ux_motion", "ux_channel", "ux_compose."))]
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    assert not OLD & {getattr(call.func, "id", getattr(call.func, "attr", "")) for call in calls}
    bound = [call.args[0] for call in calls if getattr(call.func, "id", "") == "bind"]
    assert not [arg for arg in bound if isinstance(arg, ast.Constant)], "bind takes the method, not its name"
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not names & {"dirty", "_SEAMS", "shell"}


@each
def test_its_inputs_are_in_the_constructor(stem):
    cls = _class(stem)
    inputs = inspect.signature(cls).parameters
    names = list(inputs)
    keyword = [name for name in names if inputs[name].kind is inspect.Parameter.KEYWORD_ONLY]
    assert keyword[0] == "id" and keyword[-1] == "attrs" and "class_name" in keyword
    assert all(name.startswith("class_") for name in keyword[1:-1])
    assert not [name for name in names if name.startswith("class_") and name not in keyword]
    for name, param in inputs.items():
        assert param.annotation is not param.empty, name
        assert _fixed(param.default), f"{name}: a page could change this default for everybody"
    assert not [n for n in vars(cls) if n.startswith("class_") or (n.isupper() and not n.startswith("_"))]


def _fixed(value):
    if isinstance(value, tuple):
        return all(map(_fixed, value))
    return value is None or isinstance(value, (str, int, float, bool))


@each
def test_it_paints_without_an_input_and_takes_an_id(stem):
    cls = _class(stem)
    for page, id in ((page_of(cls), cls.id), (page_of(cls, id="second_one"), "second_one")):
        assert re.match(rf'<\w+ [^>]*\bid="{id}"', page) and "data-ux-placeholder" not in page
        assert len(re.findall(rf'\sid="{id}"', page)) == 1


@each
def test_a_wrong_name_and_a_render_input_fail(stem):
    cls = _class(stem)
    with pytest.raises(TypeError, match="unexpected keyword argument 'itmes'"):
        cls(itmes=())
    with pytest.raises(TypeError):
        cls().render(shell=False)


@each
def test_it_has_a_test_of_its_own_that_checks_all_inputs(stem):
    path = Path(__file__).parents[1] / "components" / f"test_{stem}.py"
    text = path.read_text(encoding="utf-8")
    assert re.search(rf"check_inputs\(\s*{_class(stem).__name__}\b", text)
    for name in inspect.signature(_class(stem)).parameters:
        assert not name.startswith("on_") or name in text, f"{name} has no test"


# sign_in() and sign_out() need the request of a visitor, and run after ``on_...``.
REFUSED = (ValidationError, RuntimeError)


def _heard(stem):
    """The component in an app, its actions as ``(name, parameters)``, and what its ``on_...`` get."""
    cls, got = _class(stem), []
    component = cls(**{name: lambda *given, name=name: got.append((name, *given))
                       for name in inspect.signature(cls).parameters if name.startswith("on_")})
    app = App.boot("actions", strict_caps=False)
    app.add(component)
    actions = [(name, [p for p in inspect.signature(getattr(cls, name)).parameters if p != "self"])
               for name in dir(cls) if isinstance(inspect.getattr_static(cls, name), ActionMethod)]
    return app, component, actions, got


@each
def test_a_key_that_is_not_among_the_items_does_nothing(stem):
    app, component, actions, got = _heard(stem)
    before = component.__render__()
    for name, params in actions:
        if "key" in params:
            app.dispatch(f"{component.id}.{name}", key="zz")
    assert got == [] and component.__render__() == before


@each
def test_a_deed_needs_what_is_open(stem):
    """A second click, or an old page. A choice (``on_change``) may come late, a deed may not."""
    app, component, actions, got = _heard(stem)
    if getattr(component, "open", None) is not False:
        return
    for name, _ in actions:
        if inspect.getattr_static(type(component), name)._ux_behavior_caps == ("auth.logout",):  # must work from any page
            continue
        component.open = False
        app.dispatch(f"{component.id}.{name}")
    assert [call for call in got if call[0] != "on_change"] == []


@each
def test_the_app_gets_no_text_without_a_limit(stem):
    app, component, actions, got = _heard(stem)
    for name, params in actions * 2:  # the first round opens
        try:
            app.dispatch(f"{component.id}.{name}", **{param: "zz" + "x" * 5000 for param in params})
        except REFUSED:
            pass
    assert len(max(map(str, got), key=len, default="")) < 5000


@each
def test_the_docstring_says_who_can_run_the_work_of_the_app(stem):
    cls = _class(stem)
    doc = cls.__init__.__doc__ or ""
    names = [name for name in inspect.signature(cls).parameters if name.startswith("on_")]
    assert all(f"``{name}(" in doc for name in names) and (not names or "Cap" in doc)
