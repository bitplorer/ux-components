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

    def render(
        self,
        items: Items | Callable[[], Items] = (("one", "Title one", "Text one"), ("two", "Title two", "Text two")),
        groups: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two")),
        label: str = "Show",
        all_label: Content = "All",
        empty: Content = "Nothing here yet",
        submit_label: Content = "Show",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key of its group, title, text) in the order to show, or a function that gives them at each paint.

        ``groups``: (key, name). ``Timeline(value=...)``: the group each visitor starts with, ``""`` for all.
        ``submit_label``: the button that a browser without the script shows.
        """
        items = self.items() if callable(self.items) else self.items
        names = dict(groups)
        choices = [("", all_label, None), *((key, name, None) for key, name in groups)]
        rows = [
            li(
                div(names.get(group, ""), className="text-xs font-medium text-stone-600"),
                div(title, className="text-sm font-semibold"),
                div(body, className="text-sm leading-relaxed text-stone-600"),
            )
            for group, title, body in items
            if self.value in ("", group)
        ]
        return div(
            div(
                radios(
                    self.id,
                    self.choose,
                    choices,
                    self.value,
                    (
                        "flex min-h-11 cursor-pointer items-center rounded-full bg-stone-100 px-4 text-sm font-medium "
                        "has-checked:bg-stone-800 has-checked:text-stone-50 has-focus-visible:outline-2 "
                        "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
                    ),
                    submit_label,
                ),
                role="radiogroup",
                aria_label=label,
                className="flex flex-wrap gap-1",
            ),
            ul(
                *rows,
                role="list",
                className=(
                    "m-0 flex list-none flex-col gap-4 border-0 border-l border-solid border-stone-200 p-0 pl-4"
                ),
            )
            if rows
            else div(empty),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-stone-900",
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        if key in {"", *dict(self.groups)}:
            self.value = key
        return update_with(self)
