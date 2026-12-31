"""Shared overlay edge: ids, edge, swipe-on-dismiss, open plan.

Dialog / Sheet / ActionSheet / Command take ids and dismiss grammar
from this primitive, and most of them the open plan. Markup and Tailwind stay on the widget. The
defect this exists to stop is copy-pasted panel/dismiss ids plus a root swipe
token that swallows row clicks.

The panel is a ``<dialog open>`` with ``modal_attrs()``. Channel makes it a
modal one: Escape, Tab, the page behind and the focus are the browser's work,
and when the visitor closes it, Channel clicks the dismiss control once.
Without the script it is still open and can be read. Focus goes back to the
opener by its id, so give every opener one.

Isolation Law: this module never imports ux_channel or CEK.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ux_compose import fade, rise, scene, slide


KIND_EDGE = {
    "modal": "center",
    "dialog": "center",
    "sheet": "right",
    "action": "bottom",
    "actionsheet": "bottom",
}

EDGE_SWIPE = {
    "center": "click swipe.down",
    "right": "click swipe.right",
    "left": "click swipe.left",
    "bottom": "click swipe.down",
    "top": "click swipe.up",
}

# Handle (ActionSheet) adds vertical so row clicks survive. Dismiss does not.
HANDLE_SWIPE = {
    "bottom": "click swipe.down swipe.vertical threshold:48",
    "top": "click swipe.up swipe.vertical threshold:48",
}

# Shipped enter distances. Right sheet x=28; bottom actionsheet y=32.
EDGE_SLIDE = {
    "right": {"x": 28.0},
    "left": {"x": -28.0},
    "bottom": {"x": 0.0, "y": 32.0},  # without x, slide.enter() has one of its own
    "top": {"x": 0.0, "y": -32.0},
}


def rows_plan(each: str, new: str = "") -> Any:
    """For the rows of a list: one that goes fades out, the others glide to their new place, and ``new`` comes in.

    ``each``: the selector of all rows, and each has the ``id`` of its record. ``new``: the id of the one that the
    visitor has just added.
    """
    plan = scene(f"{each} rows").reduced("skip").leave(each, fade.exit(ms=120)).move(each)
    quoted = new.replace("\\", "\\\\").replace('"', '\\"')  # a key can have any character
    return plan.enter(f'[id="{quoted}"]', rise.enter(ms=180)) if new else plan


def _edge_for(kind: str, root_id: str) -> str:
    key = (kind or root_id or "modal").lower().strip()
    return KIND_EDGE.get(key, "center")


@dataclass(frozen=True)
class OverlayEdge:
    """Stable overlay ids + dismiss grammar. Not a widget.

    ``open_plan()`` and ``close_plan()`` are selectors-only (no ``html=``).
    """

    root_id: str
    kind: str = "modal"
    edge: str = "center"

    @property
    def panel_id(self) -> str:
        return f"{self.root_id}-panel"

    @property
    def dismiss_id(self) -> str:
        return f"{self.root_id}-dismiss"

    def swipe_on_dismiss(self) -> str:
        """Channel grammar for the dismiss control — never the root.

        Root ``swipe.*`` swallows row clicks (ActionSheet / Sheet defect).
        Dismiss keeps ``click`` so a tap still works without a finger swipe.
        """
        return EDGE_SWIPE.get(self.edge, "click swipe.down")

    def swipe_on_handle(self) -> str:
        """Handle grammar. Bottom sheets add vertical so row clicks survive."""
        return HANDLE_SWIPE.get(self.edge, self.swipe_on_dismiss())

    def open_plan(self) -> Any:
        """The panel comes from its edge, or rises in the middle."""
        way = EDGE_SLIDE.get(self.edge)
        recipe = slide.enter(**way, ms=240) if way else rise.enter(ms=240)
        return scene(f"{self.root_id}-open").reduced("skip").enter(f"#{self.panel_id}", recipe)

    def close_plan(self) -> Any:
        """The paint takes the panel away, and a copy of it fades out."""
        return _fades_out(self.panel_id)

    def modal_attrs(self, *, backdrop_closes: bool = True) -> dict[str, Any]:
        """Attrs of the ``<dialog>``. A question that must be answered keeps the backdrop shut."""
        attrs = {"open": True, "id": self.panel_id, "data_channel_modal": self.dismiss_id}
        return {**attrs, "closedby": "any"} if backdrop_closes else attrs


def _fades_out(panel_id: str) -> Any:
    return scene(f"{panel_id}-close").reduced("skip").leave(f"#{panel_id}", fade.exit(ms=120))


def list_plan(panel_id: str, was: object, now: object, *, y: float = -8) -> Any:
    """For a list at its button: it comes from there, and fades out.

    ``was`` and ``now``: whether it is open, before and after the press. ``None`` if that is the same, so a choice in
    an open list moves nothing. ``y=8`` for a list over its button.
    """
    if bool(was) == bool(now):
        return None
    if not now:
        return _fades_out(panel_id)
    return scene(f"{panel_id}-open").reduced("skip").enter(f"#{panel_id}", rise.enter(y=y, ms=180))


def slide_plan(target: str, forward: bool) -> Any:
    """What stands later comes from the end of the line, what stands earlier from its start."""
    x = 24 if forward else -24
    # Only the browser knows which way the page runs, so one of the two finds the target.
    plan = scene(f"{target} slides").reduced("skip")
    plan = plan.enter(f"{target}:dir(ltr)", slide.enter(x=x, ms=180))
    return plan.enter(f"{target}:dir(rtl)", slide.enter(x=-x, ms=180))


def overlay(root_id: str, *, kind: Optional[str] = None, edge: Optional[str] = None) -> OverlayEdge:
    """Factory. ``kind`` picks the default edge when ``edge`` is omitted."""
    resolved_kind = (kind or root_id or "modal").lower().strip()
    resolved_edge = edge or _edge_for(resolved_kind, root_id)
    return OverlayEdge(root_id=root_id, kind=resolved_kind, edge=resolved_edge)


__all__ = ["OverlayEdge", "list_plan", "overlay", "rows_plan", "slide_plan"]
