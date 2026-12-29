"""A few steps in order, with an end: an order, a sign-up, a setup.

State, for each visitor: ``value``, the key of the step, and ``done``. Caps: ``stepper.finish`` on ``finish``.
Going to a step needs none.
A11y: a numbered button for each step, with its name. The one that is shown has ``aria-current="step"``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, h2, notify, span, update_with


class Stepper(Component):
    value = MorphState("")
    done = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, str, Content]] = (
            ("one", "One", "The first step"),
            ("two", "Two", "The second step"),
            ("three", "Three", "The last step"),
        ),
        value: str = "",
        label: str = "Steps",
        back_label: Content = "Back",
        next_label: Content = "Continue",
        finish_label: Content = "Finish",
        finished: Content = "Done",
        again_label: Content = "Start again",
        on_finish: Callable[[], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-5 text-stone-900",
        class_steps: str = "flex min-w-0 flex-wrap items-center justify-center",
        class_step: str = (
            "flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white text-xs font-semibold text-stone-600 data-done:bg-stone-200 "
            "aria-[current=step]:border-stone-800 aria-[current=step]:bg-stone-800 aria-[current=step]:text-stone-50"
        ),
        class_line: str = "h-px min-w-4 flex-1 bg-stone-200",
        class_panel: str = "flex flex-col gap-2 rounded-2xl bg-stone-50 px-5 py-5 text-sm leading-relaxed",
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_button: str = (
            "inline-flex min-h-11 shrink-0 cursor-pointer items-center justify-center rounded-full border "
            "border-stone-200 bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        class_next: str = (
            "ml-auto inline-flex min-h-11 shrink-0 cursor-pointer items-center justify-center rounded-full border-0 "
            "bg-stone-800 px-5 text-sm font-medium text-stone-50 hover:bg-stone-700"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, what the step shows). ``value``: the key each visitor starts with, ``""`` for the first.

        ``finished`` is shown at the end. ``again_label=""``: no way back from there.
        ``on_finish()`` does the work, and needs the Cap ``stepper.finish``. It runs from the last step, and once
        until the visitor starts again.
        A visitor can go to any step, so check there that nothing is missing.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.back_label = back_label
        self.next_label = next_label
        self.finish_label = finish_label
        self.finished = finished
        self.again_label = again_label
        self.on_finish = on_finish
        self.class_name = class_name
        self.class_steps = class_steps
        self.class_step = class_step
        self.class_line = class_line
        self.class_panel = class_panel
        self.class_title = class_title
        self.class_button = class_button
        self.class_next = class_next
        self.attrs = attrs or {}

    def _at(self) -> int:
        keys = [key for key, _, _ in self.items]
        return keys.index(self.value) if self.value in keys else 0

    def _button(self, shown: Content, look: str, wiring: Mapping[str, object]):
        return button(shown, type="button", className=look, **wiring)

    def _go(self, shown: Content, at: int, look: str):
        return self._button(shown, look, bind(self.goto, key=self.items[at][0]))

    def render(self):
        return div(
            *(self._end() if self.done else self._step()), id=self.id, className=self.class_name, **self.attrs
        )

    def _end(self):
        yield div(self.finished, className=self.class_panel, role="status")
        if self.again_label:
            yield div(self._button(self.again_label, self.class_button, bind(self.again)))

    def _step(self):
        now = self._at()
        steps = []
        for at, (key, name, _) in enumerate(self.items):
            if at:
                steps.append(span("", className=self.class_line))
            steps.append(
                button(
                    str(at + 1),
                    type="button",
                    aria_label=f"{at + 1}. {name}",
                    aria_current="step" if at == now else None,
                    data_done="1" if at < now else None,
                    className=self.class_step,
                    **bind(self.goto, key=key),
                )
            )
        yield div(*steps, className=self.class_steps, role="group", aria_label=self.label)
        for _, name, body in self.items[now : now + 1]:
            yield div(h2(name, className=self.class_title), div(body), className=self.class_panel)
        yield div(
            self._go(self.back_label, now - 1, self.class_button) if now else "",
            self._go(self.next_label, now + 1, self.class_next)
            if now + 1 < len(self.items)
            else self._button(self.finish_label, self.class_next, bind(self.finish)),
            className="flex min-w-0 flex-wrap items-center gap-2",
        )

    @action
    def goto(self, key: str = ""):
        if not self.done and key in {known for known, _, _ in self.items}:
            self.value = key
        return update_with(self)

    @action
    def again(self):
        if self.done and self.again_label:
            self.value = ""
            self.done = False
        return update_with(self)

    @action(caps=("stepper.finish",))
    def finish(self):
        if self.done:
            return update_with(self)
        if self._at() + 1 < len(self.items):  # the visitor went back, in another tab
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_finish is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_finish()
        self.done = True
        return notify(said) if said else None
