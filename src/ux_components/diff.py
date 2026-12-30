"""Two versions of something: the old one, the new one, or both.

State: ``value``, which of them is shown, for each visitor. Caps: none.
A11y: a radio group named ``label``, and a named group for each version.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, div, update_with
from ux_components.radios import radios


class Diff(Component):
    value = MorphState("")

    def __init__(
        self,
        before: Content = "The old text",
        after: Content = "The new text",
        value: str = "both",
        label: str = "Version",
        before_label: str = "Before",
        after_label: str = "After",
        both_label: str = "Both",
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
        class_version: str = "rounded-2xl bg-stone-50 px-4 py-3 text-sm wrap-anywhere",
        class_heading: str = "mb-1 text-xs font-medium text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: ``"before"``, ``"after"`` or ``"both"``. It does not look for the differences itself.

        ``submit_label``: the button that a browser without the script shows.
        """
        super().__init__(id=id)
        self.before = before
        self.after = after
        self.value = value
        self.label = label
        self.before_label = before_label
        self.after_label = after_label
        self.both_label = both_label
        self.submit_label = submit_label
        self.class_name = class_name
        self.class_choices = class_choices
        self.class_item = class_item
        self.class_version = class_version
        self.class_heading = class_heading
        self.attrs = attrs or {}

    def _version(self, name: str, body: Content):
        return div(
            div(name, className=self.class_heading, aria_hidden="true"),
            div(body),
            role="group",
            aria_label=name,
            className=self.class_version,
        )

    def render(self):
        choices = (("before", self.before_label, None), ("after", self.after_label, None), ("both", self.both_label, None))
        return div(
            div(
                radios(self.id, self.choose, choices, self.value, self.class_item, self.submit_label),
                role="radiogroup",
                aria_label=self.label,
                className=self.class_choices,
            ),
            self._version(self.before_label, self.before) if self.value != "after" else "",
            self._version(self.after_label, self.after) if self.value != "before" else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key in ("before", "after", "both"):
            self.value = key
        return update_with(self)
