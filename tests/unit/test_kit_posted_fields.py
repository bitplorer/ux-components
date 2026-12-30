"""Kit ``set_field`` stores the value posted under the input's own name.

The browser posts ``email``, ``q``, ``text`` and so on, never ``value``.
Login's password is accepted and never stored.
"""
from __future__ import annotations

import pytest

from ux_compose import App, ValidationError
from ux_components.chat import Chat
from ux_components.combobox import Combobox
from ux_components.command import Command
from ux_components.login import Login
from ux_components.newsletter import Newsletter
from ux_components.tagsinput import TagsInput


def _boot(component):
    app = App.boot("Posted", level=1, strict_caps=False)
    app.add(component)
    return app


def test_login_posted_fields_arrive():
    app = _boot(Login)
    with pytest.raises(ValidationError):  # nobody can sign in with the plain card
        app.dispatch("login.submit", email="ada@atelier.test", password="secret123", name="Ada Lovelace")
    inst = app.behavior.get("login")
    assert inst.email == "ada@atelier.test"
    assert not hasattr(inst, "password")  # never stored
    assert "secret123" not in repr(vars(inst))
    assert inst.name == "Ada Lovelace"


def test_newsletter_posted_email_arrives():
    app = _boot(Newsletter)
    app.dispatch("newsletter.set_field", field="email", email="ada@atelier.test")
    assert app.behavior.get("newsletter").email == "ada@atelier.test"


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
