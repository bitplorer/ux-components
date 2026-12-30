"""What happened, in order, all of it or one group.

State: ``value``, the key of the group that is shown, for each visitor. Caps: none.
A11y: a radio group named ``label``, and a list.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, li, ul, update_with
from ux_components.radios import radios

type Items = Sequence[tuple[str, Content, Content]]


class Timeline(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "Title one", "Text one"), ("two", "Title two", "Text two")),
        groups: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two")),
        value: str = "",
        label: str = "Show",
        all_label: Content = "All",
        empty: Content = "Nothing here yet",
        submit_label: Content = "Show",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_choices: str = "flex flex-wrap gap-1",
        class_choice: str = (
            "flex min-h-11 cursor-pointer items-center rounded-full bg-stone-100 px-4 text-sm font-medium "
            "has-checked:bg-stone-800 has-checked:text-stone-50 has-focus-visible:outline-2 "
            "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_list: str = "m-0 flex list-none flex-col gap-4 border-0 border-l border-solid border-stone-200 p-0 pl-4",
        class_group: str = "text-xs font-medium text-stone-600",
        class_title: str = "text-sm font-semibold",
        class_body: str = "text-sm leading-relaxed text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key of its group, title, text) in the order to show, or a function that gives them at each paint.

        ``groups``: (key, name). ``value``: the group each visitor starts with, ``""`` for all.
        ``submit_label``: the button that a browser without the script shows.
        """
        super().__init__(id=id)
        self.items = items
        self.groups = groups
        self.value = value
        self.label = label
        self.all_label = all_label
        self.empty = empty
        self.submit_label = submit_label
        self.class_name = class_name
        self.class_choices = class_choices
        self.class_choice = class_choice
        self.class_list = class_list
        self.class_group = class_group
        self.class_title = class_title
        self.class_body = class_body
        self.attrs = attrs or {}

    def render(self):
        items = self.items() if callable(self.items) else self.items
        names = dict(self.groups)
        choices = [("", self.all_label, None), *((key, name, None) for key, name in self.groups)]
        rows = [
            li(
                div(names.get(group, ""), className=self.class_group),
                div(title, className=self.class_title),
                div(body, className=self.class_body),
            )
            for group, title, body in items
            if self.value in ("", group)
        ]
        return div(
            div(
                radios(self.id, self.choose, choices, self.value, self.class_choice, self.submit_label),
                role="radiogroup",
                aria_label=self.label,
                className=self.class_choices,
            ),
            ul(*rows, role="list", className=self.class_list) if rows else div(self.empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key in {"", *dict(self.groups)}:
            self.value = key
        return update_with(self)
