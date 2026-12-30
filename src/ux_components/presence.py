"""Who is there, and what the visitor says about themselves.

State: ``value``, the key of the visitor's own status, for each visitor. Caps: none.
A11y: a radio group named ``label``, and a list named ``people_label`` with the status as text.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, li, notify, span, ul, update_with
from ux_components.radios import radios

type People = Sequence[tuple[Content, str]]


class Presence(Component):
    value = MorphState("here")

    def render(
        self,
        people: People | Callable[[], People] = (("Name one", "here"), ("Name two", "away")),
        items: Sequence[tuple[str, str]] = (("here", "Here"), ("away", "Away")),
        label: str = "Your status",
        people_label: str = "People",
        empty: Content = "Nobody else is here",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``people``: (name, key of the status), or a function that gives them at each paint, for the visitor who asks.

        ``items``: (key, name) of each status. ``Presence(value=...)``: the key each visitor starts with.
        ``submit_label``: the button that a browser without the script shows.
        Other visitors see a status only if the app keeps it, in ``on_change(key)``. That runs before the choice is
        kept.
        It needs no Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        people = self.people() if callable(self.people) else self.people
        names = dict(items)
        rows = [
            li(
                span(name),
                span(names.get(status, ""), className="text-stone-600"),
                className=("flex justify-between gap-4 rounded-xl bg-stone-50 px-4 py-2"),
            )
            for name, status in people
        ]
        choices = [(key, name, None) for key, name in items]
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
            ul(*rows, role="list", aria_label=people_label, className="m-0 flex list-none flex-col gap-1 p-0")
            if rows
            else div(empty),
            id=self.id,
            className=class_name or "flex w-full max-w-md flex-col gap-4 text-sm text-stone-900",
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in dict(self.items):
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
