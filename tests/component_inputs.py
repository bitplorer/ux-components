"""One call that checks all inputs of a component."""
from __future__ import annotations

import inspect
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, get_args

from ux_compose import App, p

MARK = "zz-mine"
# The components that are still in the old style.
TODO = [line for line in Path(__file__).with_name("to_convert.txt").read_text(encoding="utf-8").split("\n")
        if line and not line.startswith("#")]


def page_of(cls: type, show: Callable[[Any, Any], Any] | None = None, **inputs: Any) -> str:
    """The component as the only one of an app. ``show(app, component)`` runs what opens a hidden part."""
    app = App.boot("inputs", strict_caps=False)
    component = cls(**inputs)
    app.add(component)
    if show:
        show(app, component)
    return component.__render__()


def _written_out(annotation: str, names: dict[str, Any]) -> str:
    """``Rows`` with what the module says it is. ``Content`` stays, as that is the word to look for."""
    return re.sub(
        r"\b(?!Content\b)[A-Z]\w+", lambda name: str(getattr(names.get(name[0]), "__value__", name[0])), annotation
    )


def class_parts(cls: type) -> tuple[str, ...]:
    """The names that ``classes`` takes: the keys of its ``Mapping[Literal["panel", ...], str] | None``."""
    param = inspect.signature(cls).parameters.get("classes")
    return get_args(get_args(get_args(param.annotation)[0])[0]) if param else ()


def check_inputs(cls: type, show: Callable[[Any, Any], Any] | None = None, **given: Callable[[Any], dict] | None) -> None:
    """Every input changes the page, a text is escaped, and a tag stays a tag.

    An input that is a text needs nothing. For any other, *given* has a function: it gets a text or a tag
    and returns the inputs that show it, such as ``items=lambda x: {"items": [("one", x)]}``. If it returns
    inputs without what it got, the page only has to differ. ``name=None``: the page does not show this
    input, and a test of its own covers it. A part of ``classes`` is ``class_<part>`` here.
    """
    before = page_of(cls, show)
    module = inspect.getmodule(cls)
    params = dict(inspect.signature(cls).parameters)
    parts = {f"class_{part}": lambda x, part=part: {"classes": {part: x}} for part in class_parts(cls)}
    if parts:
        params |= dict.fromkeys(parts, params.pop("classes"))
        given = parts | given
    for name, param in params.items():
        if name == "id" or name.startswith("on_") or (name in given and given[name] is None):
            continue
        if name == "attrs":
            assert f'data-mine="{MARK}"' in page_of(cls, show, attrs={"data_mine": MARK})
            continue
        assert name in given or isinstance(param.default, str), f"{cls.__name__}: check_inputs needs {name}=lambda x: ..."
        inputs = given.get(name) or (lambda x, name=name: {name: x})
        page = page_of(cls, show, **inputs(MARK))
        assert page != before, f"{name} changes nothing"
        assert MARK in page or MARK not in str(inputs(MARK)), f"{name} is not on the page"
        if "Content" in _written_out(str(param.annotation), vars(module)):
            assert "&lt;i&gt;zz&lt;/i&gt;" in page_of(cls, show, **inputs("<i>zz</i>")), f"{name}: a text is not escaped"
            assert '<p class="mine">' in page_of(cls, show, **inputs(p("zz", className="mine"))), f"{name}: a tag is lost"
