"""Every component on a page of its own, and a desk of a shop with some of them together.

    cd apps/gallery
    uxcompose serve dev

An example, not a part of the package. ``ci/look.py`` takes its pictures here.
"""
from pathlib import Path

from document import document
from settings import webassets
from shown import DESK, SHOWN
from ux_compose.build import build

_app, asgi, _bundle = build(
    Path(__file__).resolve().parent, name="gallery", host="auto", live="auto", level="auto", base="routes",
    document=document, wrap=document, cek="require",
)
webassets.mount_css(asgi)
_app.add(*DESK, *SHOWN.values())
