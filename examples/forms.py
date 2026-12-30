"""Forms — field errors, a form in steps, search/typeahead.

A refused value is a ValidationError: the form shows it one time.
Attempt counters are RefState.
The submit that *creates* an account is Cap-protected; checking an email is not.

``InSteps`` is a component of an app: a form in more than one step. Each step has a ux-valio form of its own, so
it cannot be left while a field is wrong. The last step checks everything again, because a request can come without
the steps before it.

Run:
  PYTHONPATH=src:. python examples/forms.py
"""
from dataclasses import dataclass

from ux_compose import (
    App,
    Component,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    notify,
    p,
    update_with,
)
from ux_valio import FormErrors, StringValidator, fill

from ux_components.formlayout import Field, FormLayout
from ux_components.search import Search
from ux_components.signupform import SignupForm


@dataclass
class Who:
    name: str = StringValidator(pattern=r"\s*\S", max_length=200, message="Enter a name, at most 200 characters.")


@dataclass
class Where:
    city: str = StringValidator(pattern=r"\s*\S", max_length=100, message="Enter a city, at most 100 characters.")


@dataclass
class Order(Who, Where):
    """All steps together."""


class InSteps(Component):
    step = MorphState("who")
    name = MorphState("")
    city = MorphState("")

    def render(self):
        return div(*getattr(self, f"_{self.step}")(), id=self.id)

    def _who(self):
        fields = (Field("name", "Name", autocomplete="name"),)
        yield FormLayout(fields, self.who, {"name": self.name}, "Continue", id=f"{self.id}-who")

    def _where(self):
        fields = (Field("city", "City", autocomplete="address-level2"),)
        yield FormLayout(fields, self.where, {"city": self.city}, "Continue", id=f"{self.id}-where")
        yield button("Back", type="button", **bind(self.back, to="who"))

    def _review(self):
        yield p(f"{self.name}, {self.city}")
        yield button("Back", type="button", **bind(self.back, to="where"))
        yield button("Place order", type="button", **bind(self.place))

    @action
    def who(self, form: Who):
        self.name = form.name
        self.step = "where"

    @action
    def where(self, form: Where):
        self.city = form.city
        self.step = "review"

    @action
    def back(self, to: str = ""):
        if to in ("who", "where"):
            self.step = to
        return update_with(self)

    @action(caps=("orders.place",))
    def place(self):
        try:
            order = fill(Order, {"name": self.name, "city": self.city})
        except FormErrors:
            raise ValidationError("Something is missing. Go back and fill it in.") from None
        # Here the app keeps the order.
        self.name = self.city = ""
        self.step = "who"
        return update_with(self, extra_ops=[notify(f"Ordered for {order.name}")])


def demo() -> None:
    app = App.boot("Forms")
    app.add(SignupForm, InSteps, Search)
    with app.trust():
        try:
            app.dispatch("signup.submit", email="nope")
        except ValidationError as exc:
            print("bad", exc.message, exc.fields)
        print("ok", app.dispatch("signup.submit", email="you@atelier.test"))
    print("who", app.dispatch("insteps.who", name="Noor"))
    print("where", app.dispatch("insteps.where", city="Oslo"))
    print("search", app.dispatch("search.type", q="oak"))
    strict = App.boot("Forms", strict_caps=True)
    strict.add(SignupForm)
    try:
        strict.dispatch("signup.create_account")
        print("UNEXPECTED")
    except Exception as exc:
        print("Cap Law:", type(exc).__name__)


if __name__ == "__main__":
    demo()
