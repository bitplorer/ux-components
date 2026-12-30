"""Kit ``set_field`` stores the value posted under the input's own name.

The browser posts ``q``, ``text`` and so on, never ``value``.
"""
from __future__ import annotations

from ux_compose import App
from ux_components.chat import Chat
from ux_components.combobox import Combobox
from ux_components.command import Command
from ux_components.tagsinput import TagsInput


def _boot(component):
    app = App.boot("Posted", level=1, strict_caps=False)
    app.add(component)
    return app


def test_combobox_posted_query_arrives():
    app = _boot(Combobox)
    app.dispatch("combobox.set_field", field="q", q="wool")
    assert app.behavior.get("combobox").query == "wool"
    app.dispatch("combobox.set_field", field="query", value="silk")
    assert app.behavior.get("combobox").query == "silk"


def test_command_posted_query_arrives():
    app = _boot(Command)
    app.dispatch("command.set_field", field="q", q="wool")
    assert app.behavior.get("command").query == "wool"
    app.dispatch("command.set_field", field="query", value="silk")
    assert app.behavior.get("command").query == "silk"


def test_chat_posted_text_arrives():
    app = _boot(Chat)
    app.dispatch("chat.set_field", field="text", text="held until dusk")
    assert app.behavior.get("chat").draft == "held until dusk"


def test_tagsinput_posted_tag_arrives():
    app = _boot(TagsInput)
    app.dispatch("tagsinput.set_field", tag="wool")
    assert app.behavior.get("tagsinput").draft == "wool"
