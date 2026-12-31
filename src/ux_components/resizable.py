"""Two parts side by side, and buttons that choose how wide each one is.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. The arrow keys move and choose.
The line between the parts cannot be dragged.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, notify, update_with
from ux_components.radios import radios


class Resizable(Component):
    value = MorphState("")

    def render(
        self,
        start: Content = "The first part",
        end: Content = "The second part",
        items: Sequence[tuple[str, Content, str]] = (
            ("even", "Even", "grid-cols-[1fr_1fr]"),
            ("start", "Wide start", "grid-cols-[2fr_1fr]"),
            ("end", "Wide end", "grid-cols-[1fr_2fr]"),
        ),
        label: str = "Widths",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what is shown, the two widths as a class of Tailwind, such as
        ``"grid-cols-[3fr_1fr]"``).

        ``Resizable(value=...)``: the key each visitor starts with, ``""`` for the first.
        ``submit_label``: the button that a browser without the script shows.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        widths = {key: columns for key, _, columns in items}
        for key, columns in widths.items():
            if "grid-cols-" not in str(columns):
                raise ValueError(f"{self.id}: the widths of {key!r} are {columns!r}, not a class such as 'grid-cols-[3fr_1fr]'")
        chosen = self._chosen()
        choices = [(key, shown, None) for key, shown, _ in items]
        return div(
            div(
                radios(
                    self.id,
                    self.choose,
                    choices,
                    chosen,
                    (
                        "inline-flex min-h-11 cursor-pointer items-center rounded-full bg-soft px-4 text-sm "
                        "has-checked:bg-accent has-checked:text-on-accent has-focus-visible:outline-2 "
                        "has-focus-visible:outline-offset-2 has-focus-visible:outline-ink"
                    ),
                    submit_label,
                ),
                className="flex flex-wrap gap-2",
                role="radiogroup",
                aria_label=label,
            ),
            div(
                div(start, className="min-w-0 bg-soft p-4 text-sm"),
                div(end, className="min-w-0 border-0 border-l border-solid border-line bg-surface p-4 text-sm"),
                className=(
                    "grid min-h-36 overflow-hidden rounded-2xl border border-line "
                    f"{widths.get(chosen, 'grid-cols-[1fr_1fr]')}"
                ),
            ),
            id=self.id,
            className=class_name or "flex w-full min-w-0 flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _chosen(self) -> str:
        keys = [key for key, _, _ in self.items]
        return self.value if self.value in keys else next(iter(keys), "")

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _, _ in self.items} or key == self._chosen():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
