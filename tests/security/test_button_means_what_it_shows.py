"""A button acts on what its page showed, also when the same visitor went on in another tab."""
from __future__ import annotations

from ux_components.alertdialog import AlertDialog
from ux_compose import App


def test_confirm_does_nothing_while_nothing_is_asked(monkeypatch):
    asked = []
    monkeypatch.setattr(AlertDialog, "on_confirm", lambda self: asked.append(1) or "Deleted")
    app = App.boot("closed", strict_caps=False)
    app.add(AlertDialog)
    app.dispatch("alertdialog.confirm")
    assert asked == []
