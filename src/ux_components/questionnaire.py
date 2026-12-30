"""A few questions, each with one answer out of some, and a button that sends them.

State, for each visitor: ``answers``, pairs of question and answer, and ``done``. Caps: ``form.submit`` on ``submit``.
Choosing an answer needs none.
A11y (APG Radio Group): each question is a ``<fieldset>`` with its ``<legend>``. The arrow keys move and choose.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    fieldset,
    legend,
    notify,
    update_with,
)
from ux_components.radios import radios

type Items = Sequence[tuple[str, Content, Sequence[tuple[str, Content]]]]


class Questionnaire(Component):
    answers = MorphState(())
    done = MorphState(False)

    def __init__(
        self,
        items: Items = (
            ("first", "Question one", (("a", "Answer a"), ("b", "Answer b"))),
            ("second", "Question two", (("a", "Answer a"), ("b", "Answer b"))),
        ),
        choose_label: Content = "Choose",
        submit_label: Content = "Send",
        sent: Content = "Thank you",
        on_submit: Callable[[dict[str, str]], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_question: str = "m-0 flex min-w-0 flex-col gap-1 rounded-2xl border border-stone-200 p-4",
        class_title: str = "px-1 text-sm font-medium",
        class_item: str = (
            "flex min-h-11 cursor-pointer items-center rounded-xl px-3 text-sm hover:bg-stone-50 "
            "has-checked:bg-stone-100 has-checked:font-medium "
            "has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50 "
            "hover:bg-stone-700"
        ),
        class_sent: str = "rounded-2xl bg-stone-50 px-5 py-4 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, question, its answers as (key, what is shown)).

        ``choose_label``: the button at each question that a browser without the script shows.
        ``sent`` is shown at the end. ``on_submit(answers)`` gets the answers of this visitor, such as ``{"first": "a"}``,
        and needs the Cap ``form.submit``. The keys are of ``items``. It runs once. With several worker processes, check
        there that the same answers are not kept twice.
        A visitor can leave a question out: to refuse that, it raises ``ValidationError("Answer all questions")``, and
        the answers stay.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.choose_label = choose_label
        self.submit_label = submit_label
        self.sent = sent
        self.on_submit = on_submit
        self.class_name = class_name
        self.class_question = class_question
        self.class_title = class_title
        self.class_item = class_item
        self.class_button = class_button
        self.class_sent = class_sent
        self.attrs = attrs or {}

    def _question(self, key: str, title: Content, choices: Sequence[tuple[str, Content]], answer: str):
        return fieldset(
            legend(title, className=self.class_title),
            radios(
                f"{self.id}-{key}",
                self.choose,
                [(choice, shown, None) for choice, shown in choices],
                answer,
                self.class_item,
                self.choose_label,
                question=key,
            ),
            className=self.class_question,
        )

    def _form(self):
        answers = dict(self.answers)
        yield from (self._question(key, title, choices, answers.get(key, "")) for key, title, choices in self.items)
        yield button(
            self.submit_label, type="button", id=f"{self.id}-send", className=self.class_button, **bind(self.submit)
        )

    def render(self):
        end = [div(self.sent, role="status", className=self.class_sent)]
        return div(*(end if self.done else self._form()), id=self.id, className=self.class_name, **self.attrs)

    @action
    def choose(self, question: str = "", key: str = ""):
        answers = dict(self.answers)
        known = {(asked, choice) for asked, _, choices in self.items for choice, _ in choices}
        if not self.done and (question, key) in known:
            self.answers = tuple({**answers, question: key}.items())
        return update_with(self)

    @action(caps=("form.submit",))
    def submit(self):
        # Not what the page showed: a visitor can press it before the last answer is painted. Channel sends that one first.
        if self.done:
            return update_with(self)
        if self.on_submit is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_submit(dict(self.answers))
        self.done = True
        return notify(said) if said else None
