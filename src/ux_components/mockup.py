"""A piece of a page as it looks on a wide or on a narrow screen.

State: ``value``, the key of the screen, for each visitor. Caps: none.
A11y: a radio group named ``label``. The frame is a group with the name of the screen.
"""

from collections.abc import Callable, Mapping, Sequence
from inspect import isroutine

from ux_compose import Component, Content, MorphState, action, div, update_with
from ux_components.radios import radios


class Mockup(Component):
    value = MorphState("")

    def __init__(
        self,
        body: Content | Callable[[], Content] = "Preview",
        items: Sequence[tuple[str, str, str]] = (
            ("computer", "Computer", "w-full"), ("tablet", "Tablet", "w-96"), ("phone", "Phone", "w-60"),
        ),
        value: str = "computer",
        label: str = "Screen",
        submit_label: Content = "Show",
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 text-stone-900",
        class_choices: str = "flex flex-wrap gap-1",
        class_item: str = (
            "flex min-h-11 cursor-pointer items-center rounded-full bg-stone-100 px-4 text-sm font-medium "
            "has-checked:bg-stone-800 has-checked:text-stone-50 has-focus-visible:outline-2 "
            "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_frame: str = "mx-auto max-w-full overflow-auto rounded-3xl border-8 border-stone-900 bg-white p-4 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, the class with the width). ``value``: the key each visitor starts with.

        Only the frame gets narrow: ``sm:`` and ``md:`` in ``body`` still look at the window. ``@container`` does not.
        For a ``button(**bind(...))`` in ``body`` give a function: it runs at each paint, as the right in the
        button is for one visitor. ``submit_label``: the button that a browser without the script shows.
        """
        super().__init__(id=id)
        self.body = body
        self.items = items
        self.value = value
        self.label = label
        self.submit_label = submit_label
        self.class_name = class_name
        self.class_choices = class_choices
        self.class_item = class_item
        self.class_frame = class_frame
        self.attrs = attrs or {}

    def render(self):
        choices = [(key, name, None) for key, name, _ in self.items]
        name, width = next(((name, width) for key, name, width in self.items if key == self.value), (self.label, "w-full"))
        return div(
            div(
                radios(self.id, self.choose, choices, self.value, self.class_item, self.submit_label),
                role="radiogroup",
                aria_label=self.label,
                className=self.class_choices,
            ),
            div(
                self.body() if isroutine(self.body) else self.body,
                role="group",
                aria_label=name,
                className=f"{self.class_frame} {width}",
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key in {known for known, _, _ in self.items}:
            self.value = key
        return update_with(self)
