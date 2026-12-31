"""Parts of a component that open, close or change: what moves, and only at the press that does it."""
import re
from pathlib import Path

import pytest

import ux_components
from tests.component_inputs import page_of
from ux_components.accordion import Accordion
from ux_components.alert import Alert
from ux_components.appshell import AppShell
from ux_components.banner import Banner
from ux_components.carousel import Carousel
from ux_components.consent import Consent
from ux_components.navbar import Navbar
from ux_components.navmenu import NavMenu
from ux_components.popover import Popover
from ux_components.shortcuts import Shortcuts
from ux_components.switch import Switch
from ux_components.tabs import Tabs
from ux_components.tooltip import Tooltip
from ux_components.tree import Tree
from ux_components.usermenu import UserMenu
from ux_compose import App


def _presses(component):
    app = App.boot("parts", strict_caps=False)
    app.add(component)

    def press(name, **given):
        """What moves, as (how, what), and from where if it comes from a side."""
        ops = app.dispatch(f"{component.id}.{name}", **given)
        plan = "".join(str(op) for op in ops if "'reduced': 'skip'" in str(op))
        assert "'plan'" not in str(ops) or plan
        page = component.__render__()
        moves = re.findall(r"'kind': '(track|move|leave)'.*?'(?:selector|target)': '#([\w-]+)", plan)
        assert all(kind == "leave" or f'id="{id}"' in page for kind, id in moves)
        return moves, [op.payload["target"] for op in ops if op.name == "focus"], plan

    return press


@pytest.mark.parametrize(
    ("component", "action", "off", "on", "part"),
    [
        (Accordion(open=()), "show", {"key": "two", "on": False}, {"key": "two", "on": True}, "accordion-p-two"),
        (Tree(open=()), "show", {"key": "one", "on": False}, {"key": "one", "on": True}, "tree-in-one"),
        (Popover(), "show", {"on": False}, {"on": True}, "popover-panel"),
        (Tooltip(), "show", {"on": False}, {"on": True}, "tooltip-tip"),
        (AppShell(folded=True), "fold", {"on": True}, {"on": False}, "appshell-list"),
        (Consent(value="all"), "show", {"on": False}, {"on": True}, "consent-panel"),
    ],
    ids=lambda value: getattr(value, "id", None),
)
def test_a_part_comes_in_and_goes_once(component, action, off, on, part):
    press = _presses(component)
    assert press(action, **off)[0] == []
    assert press(action, **on)[0] == [("track", part)]
    assert press(action, **on)[0] == []
    assert press(action, **off)[0] == [("leave", part)]


def test_an_answer_closes_the_question():
    press = _presses(Consent())
    assert press("show", on=False)[:2] == ([], ["consent-item-all"])  # it still has to be answered
    assert press("choose", key="needed")[:2] == ([("leave", "consent-panel")], ["consent-again"])


@pytest.mark.parametrize(("component", "press_on"), [(Tabs(), ("select", {"key": "two"})), (Switch(), ("turn", {"on": True}))])
def test_the_mark_glides_from_the_old_place(component, press_on):
    press, (name, given) = _presses(component), press_on
    part = {"tabs": "tabs-mark", "switch": "switch-knob"}[component.id]
    assert press(name, **given)[0] == [("move", part)]
    assert press(name, **given)[0] == []
    assert component.__render__().count(f'id="{part}"') == 1


@pytest.mark.parametrize(
    ("keys", "start", "to", "x"),
    [("abc", "a", "b", 24.0), ("abc", "b", "a", -24.0), ("abc", "c", "a", 24.0), ("abc", "a", "c", -24.0), ("ab", "a", "b", 24.0),
     ("ab", "b", "a", -24.0)],
)
def test_a_slide_comes_from_its_side_also_after_the_last_one(keys, start, to, x):
    press = _presses(Carousel(items=[(key, key, key) for key in keys], value=start))
    moves, _, plan = press("goto", key=to)
    assert moves == [("track", f"carousel-slide-{to}")] * 2
    assert re.findall(r":dir\((\w+)\)'.*?'x': (-?\d+\.\d)", plan) == [("ltr", str(x)), ("rtl", str(-x))]


@pytest.mark.parametrize("cls", [Alert, Banner])
def test_after_dismiss_the_focus_is_where_it_was(cls):
    component = cls()
    assert _presses(component)("dismiss")[:2] == ([], [component.id])
    assert 'tabindex="-1"' in component.__render__()


@pytest.mark.parametrize(("cls", "given"), [(Navbar, {}), (NavMenu, {}), (Popover, {"hover": True}), (Shortcuts, {}), (UserMenu, {})])
def test_what_the_browser_opens_has_the_class_of_theme_css(cls, given):
    """Only ours: a popover of the app does not change."""
    css = Path(ux_components.__file__).with_name("theme.css").read_text(encoding="utf-8")
    assert ".ux-popover {" in css and "[popover" not in css
    (tag,) = re.findall(r'<[^>]*popover="auto"[^>]*>', page_of(cls, **given))
    assert re.search(r'class="[^"]*\bux-popover\b', tag)
