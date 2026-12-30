"""A field for a coupon code.

State, for each visitor: ``code``, the code that counts now. Caps: ``coupons.redeem`` on ``apply``.
A11y: the field has its label. A refused code is said at the field, and a screen reader says the one that counts.
"""

from collections.abc import Callable, Mapping

from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    input_,
    label as label_,
    notify,
    p,
    post_form,
    update_with,
)

LONGEST = 64  # characters of a code


class Coupon(Component):
    code = MorphState("")

    def __init__(
        self,
        label: Content = "Coupon code",
        placeholder: str = "",
        submit_label: Content = "Apply",
        applied_label: str = "Applied",
        remove_label: Content = "Remove",
        on_apply: Callable[[str], str | None] | None = None,
        on_remove: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        class_applied: str = "flex items-center justify-between gap-4 text-sm",
        class_remove: str = "min-h-11 cursor-pointer border-0 bg-transparent px-2 text-sm font-medium underline",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``on_apply(code)`` checks the code, takes it off the price and remembers it for the order. It needs the Cap
        ``coupons.redeem``. It refuses with ``ValidationError("...", fields={"code": "..."})``. The app limits the
        tries. ``on_remove(code)`` takes it back and needs no Cap; without it there is no button for that. A text that
        they return is shown as a notice.
        """
        super().__init__(id=id)
        self.label = label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.applied_label = applied_label
        self.remove_label = remove_label
        self.on_apply = on_apply
        self.on_remove = on_remove
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.class_applied = class_applied
        self.class_remove = class_remove
        self.attrs = attrs or {}

    def _applied(self):
        return div(
            p(f"{self.applied_label}: {self.code}", role="status"),
            button(
                self.remove_label,
                type="button",
                className=self.class_remove,
                **bind(self.remove, code=self.code),
            ) if self.on_remove else "",
            className=self.class_applied,
        )

    def _form(self):
        field = f"{self.id}-code"
        return post_form(
            label_(self.label, className=self.class_label, html_for=field),
            input_(
                type="text",
                name="code",
                id=field,
                placeholder=self.placeholder,
                autocomplete="off",
                className=self.class_input,
            ),
            button(self.submit_label, type="submit", className=self.class_button, **bind(self.apply)),
            className=self.class_form,
        )

    def render(self):
        return div(
            self._applied() if self.code else self._form(),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action(caps=("coupons.redeem",))
    def apply(self, code: str = ""):
        if self.code:
            return update_with(self)
        code = code.strip()
        if not 0 < len(code) <= LONGEST:
            raise ValidationError("Not applied", fields={"code": f"Enter a code of at most {LONGEST} characters."})
        if self.on_apply is None:
            raise ValidationError("Not set up yet, so nothing was done.")
        said = self.on_apply(code)
        self.code = code
        return notify(said) if said else None

    @action
    def remove(self, code: str = ""):
        if not self.code or code != self.code or self.on_remove is None:
            return update_with(self)
        said = self.on_remove(code)
        self.code = ""
        return notify(said) if said else None
