"""The end of a shop: where the order goes, how it is sent, and the button that places it.

State, for each visitor: ``address``, ``changing``, if the visitor writes another one, ``way``, the key of the delivery,
and ``done``. Caps: ``orders.place`` on ``place``.
A11y: each field has its label and tells the browser what it is for. What is refused is said at the field.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import astuple, dataclass
from hashlib import sha256
from inspect import isroutine
from json import dumps

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    h2,
    input_,
    label as label_,
    notify,
    p,
    post_form,
    update_with,
)
from ux_valio import EmailValidator, StringValidator
from ux_components.radios import radios


@dataclass(repr=False)  # a log must not show where somebody lives
class Address:
    name: str = StringValidator(pattern=r"\s*\S", max_length=200, message="Enter a name, at most 200 characters.")
    email: str = EmailValidator()
    street: str = StringValidator(
        pattern=r"\s*\S", max_length=200, message="Enter a street and a number, at most 200 characters."
    )
    postcode: str = StringValidator(
        pattern=r"\s*\S", max_length=20, message="Enter a postal code, at most 20 characters."
    )
    city: str = StringValidator(pattern=r"\s*\S", max_length=100, message="Enter a city, at most 100 characters.")
    country: str = StringValidator(pattern=r"\s*\S", max_length=100, message="Enter a country, at most 100 characters.")


# What a browser knows about each field of ``Address``.
KNOWN_AS = ("name", "email", "address-line1", "postal-code", "address-level2", "country-name")


class CheckoutFlow(Component):
    address = MorphState(())
    changing = MorphState(False)
    way = MorphState("")
    done = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("post", "By post"), ("shop", "I collect it")),
        summary: Content | Callable[[], Content] = "",
        title: Content = "Where should it go?",
        name_label: Content = "Name",
        email_label: Content = "Email",
        street_label: Content = "Street and number",
        postcode_label: Content = "Postal code",
        city_label: Content = "City",
        country_label: Content = "Country",
        next_label: Content = "Continue",
        review_title: Content = "Your order",
        change_label: Content = "Change the address",
        items_label: str = "Delivery",
        submit_label: Content = "Place the order",
        finished: Content = "Thank you for your order",
        again_label: Content = "New order",
        on_place: Callable[[Address, str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_form: str = (
            "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_field: str = "flex flex-col gap-1.5",
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_address: str = "rounded-2xl bg-stone-50 px-5 py-4 text-sm leading-relaxed [&>p]:m-0",
        class_items: str = "flex flex-wrap gap-2",
        class_item: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-stone-50 px-4 "
            "text-sm font-medium has-checked:bg-stone-900 has-checked:text-stone-50 has-focus-visible:outline-2 "
            "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_change: str = "min-h-11 cursor-pointer self-start border-0 bg-transparent px-0 text-sm underline",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what is shown), the ways to send it. The first one counts until the visitor chooses.
        ``summary``: what is ordered and what it costs, or a function that gives it at each paint, for this visitor.

        ``finished`` is shown at the end. ``again_label=""``: no way back from there.

        ``on_place(address, key)`` makes the order. With several worker processes, check there that the same order is
        not made twice. ``address`` has the checked fields of ``Address``, ``key``
        is the way to send it. It needs the Cap ``orders.place``, and takes the price from the data of the app. Nothing
        is paid here: start that in ``on_place``. It refuses with a ``ValidationError``. A text that it returns is
        shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.summary = summary
        self.title = title
        self.name_label = name_label
        self.email_label = email_label
        self.street_label = street_label
        self.postcode_label = postcode_label
        self.city_label = city_label
        self.country_label = country_label
        self.next_label = next_label
        self.review_title = review_title
        self.change_label = change_label
        self.items_label = items_label
        self.submit_label = submit_label
        self.finished = finished
        self.again_label = again_label
        self.on_place = on_place
        self.class_name = class_name
        self.class_title = class_title
        self.class_form = class_form
        self.class_field = class_field
        self.class_label = class_label
        self.class_input = class_input
        self.class_address = class_address
        self.class_items = class_items
        self.class_item = class_item
        self.class_change = class_change
        self.class_button = class_button
        self.attrs = attrs or {}

    def _way(self) -> str:
        keys = [key for key, _ in self.items]
        return self.way if self.way in keys else keys[0]

    def _shown(self) -> str:
        """Tells one address from another in the button, without the address itself."""
        return sha256(dumps(self.address).encode()).hexdigest()[:16]

    def _field(self, name: str, known_as: str, value: str):
        id = f"{self.id}-field-{name}"
        return div(
            label_(getattr(self, f"{name}_label"), className=self.class_label, html_for=id),
            input_(
                type="email" if name == "email" else "text",
                name=name,
                id=id,
                value=value,
                autocomplete=known_as,
                className=self.class_input,
            ),
            className=self.class_field,
        )

    def _write(self):
        names = Address.__dataclass_fields__
        return (
            h2(self.title, className=self.class_title),
            post_form(
                *map(self._field, names, KNOWN_AS, self.address or [""] * len(names)),
                button(self.next_label, type="submit", className=self.class_button, **bind(self.save)),
                className=self.class_form,
            ),
        )

    def _review(self):
        way = self._way()
        return (
            h2(self.review_title, className=self.class_title),
            div(self.summary() if isroutine(self.summary) else self.summary),
            div(*map(p, self.address), className=self.class_address),
            button(self.change_label, type="button", className=self.class_change, **bind(self.change)),
            div(
                radios(
                    self.id,
                    self.choose,
                    [(key, shown, None) for key, shown in self.items],
                    way,
                    self.class_item,
                    self.items_label,
                ),
                className=self.class_items,
                role="radiogroup",
                aria_label=self.items_label,
            ),
            button(
                self.submit_label,
                type="button",
                className=self.class_button,
                **bind(self.place, key=way, address=self._shown()),
            ),
        )

    def render(self):
        if self.done:
            inside = [p(self.finished, role="status")]
            if self.again_label:
                inside.append(button(self.again_label, type="button", className=self.class_button, **bind(self.again)))
        else:
            inside = self._write() if self.changing or not self.address else self._review()
        return div(*inside, id=self.id, className=self.class_name, **self.attrs)

    @action
    def save(self, form: Address):
        if not self.done:
            self.address = tuple(text.strip() for text in astuple(form))
            self.changing = False
        return update_with(self)

    @action
    def change(self):
        self.changing = True
        return update_with(self)

    @action
    def choose(self, key: str = ""):
        if key in {known for known, _ in self.items}:
            self.way = key
        return update_with(self)

    @action
    def again(self):
        if self.again_label:
            self.done = False
        return update_with(self)

    @action(caps=("orders.place",))
    def place(self, key: str = "", address: str = ""):
        if self.done:
            return update_with(self)
        # Not what the page of this button showed.
        if not self.address or self.changing or key != self._way() or address != self._shown():
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_place is None:
            return notify("Not set up yet, so nothing was ordered.")
        said = self.on_place(Address(*self.address), key)
        self.done = True
        self.address = ()  # the app has it now
        return notify(said) if said else None
