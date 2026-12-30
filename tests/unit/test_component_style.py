"""The style of CONTRIBUTING.md, for every component that is not in ``tests/to_convert.txt`` any more."""
from __future__ import annotations

import ast
import importlib
import inspect
import re
from collections import Counter
from pathlib import Path

import pytest

import ux_components
from tests.component_inputs import TODO, check_inputs, class_parts, page_of
from tests.visitor_flow import page_controls
from ux_behavior.action import ActionMethod
from ux_behavior.validate import action_signature
from ux_components.fieldset import Fieldset
from ux_components.menubar import Menubar
from ux_components.settings import Settings
from ux_compose import App, Component, Content, MorphState, RefState, ValidationError, div, raw

ROOT = Path(ux_components.__file__).parent
STEMS = sorted({path.stem for path in ROOT.glob("*.py")} - {"__init__", "_ports", "catalog", "overlay", "radios", "months", "parts"})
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
def test_a_list_of_tabs_or_menu_items_has_its_keys(stem):
    tags = [{word.arg: word.value for word in node.keywords} for node in ast.walk(_tree(stem)) if isinstance(node, ast.Call)]
    lists = [tag for tag in tags if isinstance(tag.get("role"), ast.Constant)
             and tag["role"].value in {"menu", "menubar", "listbox", "tablist", "toolbar"}]
    assert all("data_channel_keys" in tag for tag in lists)
    items = {tag["role"].value for tag in tags if isinstance(tag.get("role"), ast.Constant)}
    assert lists or not items & {"menuitem", "option", "tab"}, "an item stands in no list"


@each
def test_no_role_promises_keys_that_nobody_handles(stem):
    """``radios()`` has the keys of the browser. The others have none here: take a table, a list, or an ``<input>``."""
    tags = [{word.arg: word.value for word in node.keywords} for node in ast.walk(_tree(stem)) if isinstance(node, ast.Call)]
    roles = {tag["role"].value for tag in tags if isinstance(tag.get("role"), ast.Constant)}
    assert not roles & {"radio", "grid", "gridcell", "treegrid", "tree", "treeitem", "feed", "slider", "spinbutton"}


def _has_constructor(stem):
    return any(isinstance(node, ast.FunctionDef) and node.name == "__init__" for node in ast.walk(_tree(stem)))


@pytest.mark.parametrize("stem", [stem for stem in DONE if not _has_constructor(stem)])
def test_its_inputs_are_the_parameters_of_render(stem):
    cls = _class(stem)
    inputs = dict([*inspect.signature(cls.render).parameters.items()][1:])
    assert [name for name in inputs if name.startswith("class_")] == ["class_name"] and "classes" not in inputs
    assert [*inputs][-2:] == ["class_name", "attrs"] and inputs["class_name"].default == ""
    for name, param in inputs.items():
        assert param.annotation is not param.empty, name
        assert _fixed(param.default), f"{name}: a page could change this default for everybody"
    module = vars(inspect.getmodule(cls))
    assert not [name for name in [*module, *vars(cls)] if name.isupper()], "classes stand at their tags"


@pytest.mark.parametrize("stem", [stem for stem in DONE if _has_constructor(stem)])
def test_its_inputs_are_in_the_constructor(stem):
    cls = _class(stem)
    inputs = inspect.signature(cls).parameters
    names = list(inputs)
    keyword = [name for name in names if inputs[name].kind is inspect.Parameter.KEYWORD_ONLY]
    assert keyword[:2] == ["id", "class_name"] and keyword[-1] == "attrs"
    # One change moves the rest from ``class_<part>`` to ``classes``. Nobody adds a ``class_<part>``.
    assert keyword[2:-1] in ([], ["classes"]) or all(name.startswith("class_") for name in keyword[2:-1])
    used = {node.args[0].value for node in ast.walk(_tree(stem))
            if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.classes.get"}
    assert used == set(class_parts(cls)), "a name of ``classes`` without a tag, or a tag whose name is missing there"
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


ONE = (("one", "One"),)


@pytest.mark.parametrize("component", [
    Fieldset(items=(("label", "Label"),)),
    Settings(items=(("size", "Size", (("label", "Label"),)),)),
    Menubar(items=(("file", "File", ONE), ("m-file", "More", ONE))),
], ids=lambda component: component.id)
def test_a_key_does_not_take_the_id_of_another_part(component):
    app = App.boot("ids", strict_caps=False)
    app.add(component)
    if isinstance(component, Menubar):
        component.open = "file"
    ids = re.findall(r'\sid="([^"]+)"', component.__render__())
    assert len(ids) == len(set(ids)), ids


@each
def test_a_field_that_keeps_its_text_is_in_a_form_with_an_id(stem):
    """Without the id Channel only warns, and the text that was typed is gone."""
    component = _class(stem)()
    if getattr(component, "open", None) is False:
        component.open = True
    for form in re.findall(r"<form\b.*?</form>", component.__render__(), re.S):
        assert "data-ux-keep-value" not in form or re.match(r'<form[^>]*\sid="', form)


@each
def test_a_wrong_name_and_a_render_input_fail(stem):
    cls = _class(stem)
    with pytest.raises(TypeError, match="unexpected keyword argument 'itmes'"):
        cls(itmes=())
    with pytest.raises(TypeError):
        cls().render(shell=False)
    if parts := class_parts(cls):
        with pytest.raises(TypeError, match=f"classes has no 'pannel', only {', '.join(parts)}"):
            cls(classes={"pannel": "p-2"})


@each
def test_it_has_a_test_of_its_own_that_checks_all_inputs(stem):
    path = Path(__file__).parents[1] / "components" / f"test_{stem}.py"
    text = path.read_text(encoding="utf-8")
    assert re.search(rf"check_inputs\(\s*{_class(stem).__name__}\b", text)
    for name in inspect.signature(_class(stem)).parameters:
        assert not name.startswith("on_") or name in text, f"{name} has no test"


# What a visitor types where neither "zz" nor the value of the page gets as far as ``on_...``.
TYPED = {
    "checkoutflow": {"name": "Ada", "email": "ada@example.com", "street": "1 High Street", "postcode": "0150", "city": "Oslo", "country": "Norway"},
    "login": {"name": "Ada", "email": "ada@example.com", "password": "analytical 1"},
    "newsletter": {"email": "ada@example.com"},
    "otp": {"code": "123456"},
    "passwordfield": {"password": "analytical 1"},
    "slider": {"value": 7},
}

# sign_in() and sign_out() need the request of a visitor, and run after ``on_...``.
REFUSED = (ValidationError, RuntimeError)


def _heard(stem, no=()):
    """The component in an app, its actions as ``(name, parameters)``, and what its ``on_...`` get.

    With something in *no* they refuse it.
    """
    cls, got = _class(stem), []

    def on(name):
        def heard(*given):
            got.append((name, *given))
            if no:
                raise ValidationError(no[0])

        return heard

    component = cls(**{name: on(name) for name in inspect.signature(cls).parameters if name.startswith("on_")})
    app = App.boot("actions", strict_caps=False)
    app.add(component)
    actions = [(name, list(action_signature(getattr(cls, name)).parameters))
               for name in dir(cls) if isinstance(inspect.getattr_static(cls, name), ActionMethod)]
    return app, component, actions, got


def _press(app, action, given):
    """What the page gets back, or None if it is refused with a message."""
    try:
        return str(app.dispatch(action, **given))
    except REFUSED:
        return None


def _buttons(component, all=False):
    """The controls of the page now, as (action, what it sends). An action that says "Each press counts." is left out.

    Four of each action are enough: the 31 days of a month, each pressed after each other one, take minutes.
    """
    seen = Counter()
    for control in page_controls(component.__render__()):
        seen[control["action"]] += 1
        if seen[control["action"]] > 4:
            continue
        method = inspect.getattr_static(type(component), control["action"].removeprefix(f"{component.id}."))
        if all or method._ux_behavior_caps != ("auth.logout",) and "Each press counts." not in (method.__doc__ or ""):
            types = action_signature(method).parameters
            # Without a channel the page has "True" for True.
            yield control["action"], {
                name: ast.literal_eval(value) if types[name].annotation in (bool, int) else value
                for name, value in {**control["sealed"], **control["form"]}.items()
            }


@each
def test_a_button_pressed_twice_does_what_it_says_once(stem):
    """The second press is one of an old page: the same state, no work for the app, and the page is painted again."""
    for first in [None, *_buttons(_heard(stem)[1])]:
        app, component, _, _ = _heard(stem)
        if first:
            _press(app, *first)
        for button in _buttons(component):
            app, component, _, got = _heard(stem)
            if first:
                _press(app, *first)
            _press(app, *button)
            page, heard = component.__render__(), list(got)
            again = _press(app, *button)
            assert component.__render__() == page, button
            method = inspect.getattr_static(type(component), button[0].removeprefix(f"{component.id}."))
            # Here ``on_...`` changes nothing, so an app that keeps it cannot see that it is done.
            assert got == heard or "The app keeps it." in (method.__doc__ or ""), button
            assert again is None or f"#{component.id}" in again, f"{button}: an old page stays old"


STATES = type(MorphState(0)), type(RefState(0))


def _state(component):
    fields = [item for cls in type(component).__mro__ for item in vars(cls).items()]
    return {name: getattr(component, name) for name, field in fields if isinstance(field, STATES)}


@each
def test_what_the_app_refuses_is_not_kept(stem):
    """Ask the app first, then remember: a state that is changed before ``on_...`` raises would stay."""
    asked = set()

    def after(first):
        app, component, _, got = _heard(stem, no := [])
        if first == "open":  # its button is elsewhere on the page
            component.open = True
        elif first:
            _press(app, *first)
        no.append("Not today")
        return app, component, got

    closed = getattr(_heard(stem)[1], "open", None) is False
    buttons = [*_buttons(_heard(stem)[1], all=True)]
    filled = [(action, {name: value or TYPED.get(stem, {}).get(name, "zz") for name, value in given.items()})
              for action, given in buttons if "" in given.values()]
    for first in [None, *["open"][:closed], *buttons, *filled]:
        sent = [*_buttons(after(first)[1], all=True)]
        typed = [(action, {name: value or "zz" for name, value in given.items()}) for action, given in sent if "" in given.values()]
        typed += [(action, given | {name: value for name, value in TYPED.get(stem, {}).items() if name in given}) for action, given in sent]
        for action, given in sent + typed:
            app, component, got = after(first)
            before, calls = _state(component), len(got)
            _press(app, action, given)
            if len(got) > calls:
                asked.add(got[-1][0])
                assert _state(component) == before, (action, given)
    assert asked == {name for name in inspect.signature(_class(stem)).parameters if name.startswith("on_")}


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
    doc = (cls.__init__ if _has_constructor(stem) else cls.render).__doc__ or ""
    names = [name for name in inspect.signature(cls).parameters if name.startswith("on_")]
    assert all(f"``{name}(" in doc for name in names) and (not names or "Cap" in doc)
