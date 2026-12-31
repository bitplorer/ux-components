"""Asks if the page may use what it does not need, such as statistics. The visitor can change the answer.

State, for each visitor: ``value``, the key of the answer, ``""`` until there is one, and ``open``, to answer again.
Caps: none.
A11y: a region named by its title. All answers are buttons that look the same.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    focus,
    h2,
    notify,
    section,
    update_with,
)


class Consent(Component):
    open = MorphState(False)
    value = MorphState("")

    def render(
        self,
        title: Content = "Title",
        body: Content = "What is asked for, and why",
        items: Sequence[tuple[str, Content]] = (("all", "Allow all"), ("needed", "Only what is needed")),
        again_label: Content = "Change my answer",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the button shows). ``Consent(value=...)``: the answer each visitor starts with, ``""``
        to ask.

        The component only asks. Read ``value`` before you load what needs a yes; ``""`` is no yes.
        The answer is kept as long as the state of the visitor. To keep it longer, store it in ``on_change(key)``.
        That runs before the answer is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        return div(
            self._panel()
            if self._asks()
            else button(
                again_label,
                type="button",
                id=f"{self.id}-again",
                className=(
                    "min-h-11 cursor-pointer rounded-full border border-line bg-surface px-5 text-sm font-medium "
                    "text-ink hover:bg-soft"
                ),
                **bind(self.show),
            ),
            id=self.id,
            className=class_name or "text-ink",
            **(attrs or {}),
        )

    def _asks(self) -> bool:
        return self.open or not self.value

    def _panel(self):
        title_id = f"{self.id}-title"
        answers = [
            button(
                shown,
                type="button",
                id=f"{self.id}-item-{key}",
                aria_pressed=("true" if key == self.value else "false") if self.value else None,
                className=(
                    "min-h-11 cursor-pointer rounded-full border border-line bg-surface px-5 text-sm font-medium "
                    "text-ink hover:bg-soft"
                ),
                **bind(self.choose, key=key),
            )
            for key, shown in self.items
        ]
        return section(
            h2(self.title, id=title_id, className="m-0 font-serif text-xl font-semibold tracking-tight"),
            div(self.body, className="text-sm leading-relaxed text-muted"),
            div(*answers, className="flex flex-wrap gap-2"),
            id=f"{self.id}-panel",
            aria_labelledby=title_id,
            className="flex w-full flex-col gap-3 rounded-3xl border border-line bg-surface p-6",
        )

    @action
    def show(self, on: bool = True):
        was = self._asks()
        self.open = on
        # The answer that is kept: a second quick press must not give another one.
        now = self.value if self.value in {key for key, _ in self.items} else self.items[0][0]
        return self._painted(was, f"item-{now}" if self._asks() else "again")

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _ in self.items}:
            return update_with(self)
        was = self._asks()
        if key == self.value:
            self.open = False
            return self._painted(was, "again")
        said = self.on_change(key) if self.on_change else None
        self.value = key
        self.open = False
        return self._painted(was, "again", *([notify(said)] if said else []))

    def _painted(self, was: bool, to: str, *ops):
        """The pressed button is gone, so the focus goes to the one in its place."""
        plan = list_plan(f"{self.id}-panel", was, self._asks())
        return update_with(self, plan, extra_ops=[focus(f"{self.id}-{to}"), *ops])
