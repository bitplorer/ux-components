"""No component keeps an unlimited text or list from a visitor.

Every action of every component gets a long text in every parameter, as if no button had signed one.
"""
from __future__ import annotations

import importlib
import inspect
import pkgutil

import pytest
import ux_components
from ux_behavior.action import ActionMethod
from ux_behavior.validate import action_signature

from ux_compose import App, Component, ValidationError

LONGEST = 2000  # characters of one text: the draft of AutoSave
MOST = 100  # rows of one list: Chat and Comments


def _actions(cls):
    names = [name for name in dir(cls) if isinstance(inspect.getattr_static(cls, name), ActionMethod)]
    for name in names:
        params = [p for p in action_signature(getattr(cls, name)).parameters if p not in ("principal", "ctx")]
        if params:
            yield name, params


def _components():
    for info in pkgutil.iter_modules(ux_components.__path__):
        module = importlib.import_module(f"ux_components.{info.name}")
        for cls in vars(module).values():
            if isinstance(cls, type) and issubclass(cls, Component) and cls.__module__ == module.__name__:
                yield cls


CASES = [(cls, name, params) for cls in _components() for name, params in _actions(cls)]


def _texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        yield from _texts([*value, *value.values()])
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            yield from _texts(item)


def _kept(inst):
    """The typed texts in the state of the component, and in its own attributes."""
    names = {name for cls in type(inst).mro() for name in vars(cls)} | set(vars(inst))
    return [t for name in names if not name.startswith("__") for t in _texts(getattr(inst, name, None)) if "zz" in t]


@pytest.mark.parametrize("cls, name, params", CASES, ids=lambda v: v if isinstance(v, str) else getattr(v, "__name__", ""))
def test_a_text_of_a_visitor_is_cut_or_refused(cls, name, params):
    app = App.boot("Limits", level=1, strict_caps=False)
    app.add(cls)
    inst = app.behavior.get(cls.id)

    def post(turn, sent, text="x" * 5000):
        try:
            app.dispatch(f"{cls.id}.{name}", **{p: f"{turn}zz{text}" for p in sent})
        except (ValidationError, ValueError):  # refused
            pass

    for sent in {(p,) for p in params} | {tuple(params)}:
        post(0, sent)
        assert all(len(text) <= LONGEST for text in _kept(inst)), sent
        rows, turn = -1, 0
        while rows < len(_kept(inst)) <= MOST:  # until one more row does not make it longer
            rows, turn = len(_kept(inst)), turn + 1
            post(turn, sent, "")
        assert len(_kept(inst)) <= MOST, sent


def test_every_component_is_tried():
    assert len(CASES) > 100
