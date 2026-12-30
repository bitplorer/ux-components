"""Kit ``set_field`` stores the value posted under the input's own name.

The browser posts ``q``, ``text`` and so on, never ``value``.
"""
from __future__ import annotations

from ux_compose import App
from ux_components.tagsinput import TagsInput


def _boot(component):
    app = App.boot("Posted", level=1, strict_caps=False)
    app.add(component)
    return app




def test_tagsinput_posted_tag_arrives():
    app = _boot(TagsInput)
    app.dispatch("tagsinput.set_field", tag="wool")
    assert app.behavior.get("tagsinput").draft == "wool"
