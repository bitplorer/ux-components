from dataclasses import dataclass
from shared import BUTTON, find, messages, orders, remove, taking
from ux_compose import Component, notify, action, bind, button, current_theme, div, h1, set_theme, update_with
from ux_components.formlayout import Field, FormLayout
from ux_valio import BooleanValidator, EmailValidator, StringValidator


@dataclass
class Shop:
    name: str = StringValidator(pattern=r"\s*\S", max_length=80, message="Enter the name of the shop.")
    mail: str = EmailValidator()
    day: str = StringValidator(in_choice=("mon", "tue"), message="Choose a day.")
    daily: bool = BooleanValidator()


class Theme(Component):
    id = "theme"

    def render(self):
        now = current_theme()
        return div(
            *(
                button(
                    text, type="button", aria_pressed=str(now == theme).lower(),
                    className="min-h-11 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-sm text-muted "
                    "transition-colors duration-quick hover:text-ink aria-pressed:bg-soft aria-pressed:text-ink",
                    **bind(self.choose, theme=theme),
                )
                for theme, text in (("light", "Light"), ("dark", "Dark"), ("", "Like my device"))
            ),
            id=self.id, role="group", aria_label="Theme", className="flex",
        )

    @action
    def choose(self, theme: str):
        return update_with(self, extra_ops=[set_theme(theme)])


class Index(Component):
    id = "index"

    def render(self):
        quiet = BUTTON + " border border-line bg-surface text-ink hover:bg-soft"
        return div(
            div(h1("Orders", className="m-0 text-3xl font-semibold"), Theme(), className="flex flex-wrap items-center justify-between gap-4"),
            div(
                find,
                button("Remove order 1043", type="button", id="remove-open", className=quiet, **bind(remove.ask, id="1043")),
                button("Send the list", type="button", className=quiet, **bind(messages.push, message="The list is on its way")),
                button("Print labels", type="button", className=quiet,
                       **bind(messages.push, message="The printer is out of paper. Fill it, then print again.", kind="error")),
                className="flex flex-wrap gap-3",
            ),
            taking,
            orders,
            FormLayout(
                fields=(
                    Field("name", "Name of the shop", "text", "organization"),
                    Field("mail", "Email for new orders", "email", "email", hint="We write to it when an order comes in."),
                    Field("day", "First pick-up", choices=(("", "Choose one"), ("mon", "Monday"), ("tue", "Tuesday"))),
                    Field("daily", "One message a day instead of one for each order", "checkbox"),
                ),
                submit=self.save,
            ),
            messages,
            remove,
            id=self.id,
            className="mx-auto flex max-w-3xl flex-col gap-8 px-5 py-10 text-ink",
        )

    @action
    def save(self, form: Shop):
        return update_with(self, extra_ops=[notify("Saved")])
