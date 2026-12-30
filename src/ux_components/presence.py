"""Who is there, and what the visitor says about themselves.

State: ``value``, the key of the visitor's own status, for each visitor. Caps: none.
A11y: a radio group named ``label``, and a list named ``people_label`` with the status as text.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, li, notify, span, ul, update_with
from ux_components.radios import radios

type People = Sequence[tuple[Content, str]]


class Presence(Component):
    value = MorphState("")

    def __init__(
        self,
        people: People | Callable[[], People] = (("Name one", "here"), ("Name two", "away")),
        items: Sequence[tuple[str, str]] = (("here", "Here"), ("away", "Away")),
        value: str = "here",
        label: str = "Your status",
        people_label: str = "People",
        empty: Content = "Nobody else is here",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-md flex-col gap-4 text-sm text-stone-900",
        class_choices: str = "flex flex-wrap gap-1",
        class_item: str = (
            "flex min-h-11 cursor-pointer items-center rounded-full bg-stone-100 px-4 text-sm font-medium "
            "has-checked:bg-stone-800 has-checked:text-stone-50 has-focus-visible:outline-2 "
            "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_list: str = "m-0 flex list-none flex-col gap-1 p-0",
        class_person: str = "flex justify-between gap-4 rounded-xl bg-stone-50 px-4 py-2",
        class_status: str = "text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``people``: (name, key of the status), or a function that gives them at each paint, for the visitor who asks.

        ``items``: (key, name) of each status. ``value``: the key each visitor starts with.
        ``submit_label``: the button that a browser without the script shows.
        Other visitors see a status only if the app keeps it, in ``on_change(key)``. That runs before the choice is kept.
        It needs no Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.people = people
        self.items = items
        self.value = value
        self.label = label
        self.people_label = people_label
        self.empty = empty
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_choices = class_choices
        self.class_item = class_item
        self.class_list = class_list
        self.class_person = class_person
        self.class_status = class_status
        self.attrs = attrs or {}

    def render(self):
        people = self.people() if callable(self.people) else self.people
        names = dict(self.items)
        rows = [
            li(span(name), span(names.get(status, ""), className=self.class_status), className=self.class_person)
            for name, status in people
        ]
        choices = [(key, name, None) for key, name in self.items]
        return div(
            div(
                radios(self.id, self.choose, choices, self.value, self.class_item, self.submit_label),
                role="radiogroup",
                aria_label=self.label,
                className=self.class_choices,
            ),
            ul(*rows, role="list", aria_label=self.people_label, className=self.class_list) if rows else div(self.empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in dict(self.items):
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
