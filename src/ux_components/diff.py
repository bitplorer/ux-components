"""Two versions of something: the old one, the new one, or both.

State: ``value``, which of them is shown, for each visitor. Caps: none.
A11y: a radio group named ``label``, and a named group for each version.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, div, update_with
from ux_components.radios import radios


class Diff(Component):
    value = MorphState("both")

    def render(
        self,
        before: Content = "The old text",
        after: Content = "The new text",
        label: str = "Version",
        before_label: str = "Before",
        after_label: str = "After",
        both_label: str = "Both",
        submit_label: Content = "Show",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``Diff(value=...)``: ``"before"``, ``"after"`` or ``"both"``. It does not look for the differences itself.

        ``submit_label``: the button that a browser without the script shows.
        """
        choices = (("before", before_label, None), ("after", after_label, None), ("both", both_label, None))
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
            self._version(before_label, before) if self.value != "after" else "",
            self._version(after_label, after) if self.value != "before" else "",
            id=self.id,
            className=class_name or "flex w-full flex-col gap-4 text-stone-900",
            **(attrs or {}),
        )

    def _version(self, name: str, body: Content):
        return div(
            div(name, className="mb-1 text-xs font-medium text-stone-600", aria_hidden="true"),
            div(body),
            role="group",
            aria_label=name,
            className="rounded-2xl bg-stone-50 px-4 py-3 text-sm wrap-anywhere",
        )

    @action
    def choose(self, key: str = ""):
        if key in ("before", "after", "both"):
            self.value = key
        return update_with(self)
