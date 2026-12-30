"""Asks if the page may use what it does not need, such as statistics. The visitor can change the answer.

State, for each visitor: ``value``, the key of the answer, ``""`` until there is one, and ``open``, to answer again. Caps: none.
A11y: a region named by its title. All answers are buttons that look the same.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, focus, h2, notify, section, update_with


class Consent(Component):
    open = MorphState(False)
    value = MorphState("")

    def __init__(
        self,
        title: Content = "Title",
        body: Content = "What is asked for, and why",
        items: Sequence[tuple[str, Content]] = (("all", "Allow all"), ("needed", "Only what is needed")),
        value: str = "",
        again_label: Content = "Change my answer",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "text-stone-900",
        class_panel: str = "flex w-full flex-col gap-3 rounded-3xl border border-stone-200 bg-white p-6",
        class_title: str = "m-0 font-serif text-xl font-semibold tracking-tight",
        class_body: str = "text-sm leading-relaxed text-stone-600",
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what the button shows). ``value``: the answer each visitor starts with, ``""`` to ask.

        The component only asks. Read ``value`` before you load what needs a yes; ``""`` is no yes.
        The answer is kept as long as the state of the visitor. To keep it longer, store it in ``on_change(key)``.
        That runs before the answer is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.items = items
        self.value = value
        self.again_label = again_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_panel = class_panel
        self.class_title = class_title
        self.class_body = class_body
        self.class_button = class_button
        self.attrs = attrs or {}

    def _panel(self):
        title_id = f"{self.id}-title"
        answers = [
            button(
                shown,
                type="button",
                id=f"{self.id}-item-{key}",
                aria_pressed=("true" if key == self.value else "false") if self.value else None,
                className=self.class_button,
                **bind(self.choose, key=key),
            )
            for key, shown in self.items
        ]
        return section(
            h2(self.title, id=title_id, className=self.class_title),
            div(self.body, className=self.class_body),
            div(*answers, className="flex flex-wrap gap-2"),
            aria_labelledby=title_id,
            className=self.class_panel,
        )

    def render(self):
        asks = self.open or not self.value
        return div(
            self._panel()
            if asks
            else button(
                self.again_label,
                type="button",
                id=f"{self.id}-again",
                className=self.class_button,
                **bind(self.show),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        # The answer that is kept: a second quick press must not give another one.
        now = self.value if self.value in {key for key, _ in self.items} else self.items[0][0]
        return self._painted(f"item-{now}" if on or not self.value else "again")

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _ in self.items}:
            return update_with(self)
        if key == self.value:
            self.open = False
            return self._painted("again")
        said = self.on_change(key) if self.on_change else None
        self.value = key
        self.open = False
        return self._painted("again", *([notify(said)] if said else []))

    def _painted(self, to: str, *ops):
        """The pressed button is gone, so the focus goes to the one in its place."""
        return update_with(self, extra_ops=[focus(f"{self.id}-{to}"), *ops])
