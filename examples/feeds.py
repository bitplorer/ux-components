"""Feeds — carousel, comments, timeline, empty state, reorder, feed.

Collections that are not a shelf, table, or kanban. Encoding is unchanged:

    filter / slide / order    MorphState (names, never positions)
    comments / events         data of the app, given to render
    one-shot                  notify
    moderate / delete         Cap

Keyed ids (``id="cmt-1"``, ``id="tl-cut"``) are presence. Morph-then-Play
can later stagger survivors with zero rewrite.

Run:
  PYTHONPATH=src:. python examples/feeds.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.carousel import Carousel
from ux_components.comments import Comments
from ux_components.emptystate import EmptyState
from ux_components.feed import Feed
from ux_components.reorderlist import ReorderList
from ux_components.timeline import Timeline


def demo() -> None:
    app = App.boot("Feeds")
    app.add(Carousel, Comments(on_send=lambda text, to: None), Timeline, EmptyState, ReorderList, Feed)
    print("car", app.dispatch("carousel.goto", key="two"))
    with app.trust():
        print("cmt", app.dispatch("comments.send", text="held"))
    print("tl", app.dispatch("timeline.choose", key="two"))
    print("ord", app.dispatch("reorderlist.move", key="two", before="one"))
    print("feed", app.dispatch("feed.show", count=10))
    strict = App.boot("Feeds", strict_caps=True)
    strict.add(Comments)
    try:
        strict.dispatch("comments.remove")
        print("UNEXPECTED moderate")
    except Exception as exc:
        print("Cap Law:", type(exc).__name__)


if __name__ == "__main__":
    demo()
