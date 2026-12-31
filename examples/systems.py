"""Systems — chat, notification center, tree, skeleton, consent, theme, language, stepper, rating, tags, inline edit.

These are the remaining 99% cases: each is still Morph/Ref + @action + update_with.
No new framework verbs.

Run:
  PYTHONPATH=src:. python examples/systems.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.chat import Chat
from ux_components.consent import Consent
from ux_components.inlineedit import InlineEdit
from ux_components.notifycenter import NotifyCenter
from ux_components.rating import Rating
from ux_components.skeleton import Skeleton
from ux_components.stepper import Stepper
from ux_components.tabs import Tabs
from ux_components.tagsinput import TagsInput
from ux_components.themeswitch import ThemeSwitch
from ux_components.tree import Tree

language = Tabs(
    id="language", label="Language",
    items=(("en", "English", "The kitchen closes at nine."), ("hi", "हिंदी", "रसोई नौ बजे बंद होती है।")),
)


def demo() -> None:
    app = App.boot("Systems")
    app.add(
        Chat(on_send=lambda text: None), NotifyCenter, Tree, Skeleton, Consent, ThemeSwitch, Stepper, Rating, TagsInput,
        InlineEdit, language,
    )
    with app.trust():
        print("chat", app.dispatch("chat.send", text="held"))
    print("tree", app.dispatch("tree.choose", key="two"))
    print("step", app.dispatch("stepper.goto", key="two"))
    print("rate", app.dispatch("rating.choose", key="five"))


if __name__ == "__main__":
    demo()
