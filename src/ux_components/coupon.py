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

    def render(
        self,
        label: Content = "Coupon code",
        placeholder: str = "",
        submit_label: Content = "Apply",
        applied_label: str = "Applied",
        remove_label: Content = "Remove",
        on_apply: Callable[[str], str | None] | None = None,
        on_remove: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``on_apply(code)`` checks the code, takes it off the price and remembers it for the order. It needs the Cap
        ``coupons.redeem``. It refuses with ``ValidationError("...", fields={"code": "..."})``. The app limits the
        tries. ``on_remove(code)`` takes it back and needs no Cap; without it there is no button for that. A text that
        they return is shown as a notice.
        """
        return div(
            self._applied() if self.code else self._form(),
            id=self.id,
            className=class_name or "w-full max-w-xl text-stone-900",
            **(attrs or {}),
        )

    def _applied(self):
        return div(
            p(f"{self.applied_label}: {self.code}", role="status"),
            button(
                self.remove_label,
                type="button",
                className="min-h-11 cursor-pointer border-0 bg-transparent px-2 text-sm font-medium underline",
                **bind(self.remove, code=self.code),
            )
            if self.on_remove
            else "",
            className="flex items-center justify-between gap-4 text-sm",
        )

    def _form(self):
        field = f"{self.id}-code"
        return post_form(
            label_(self.label, className="text-sm font-medium", html_for=field),
            input_(
                type="text",
                name="code",
                id=field,
                placeholder=self.placeholder,
                autocomplete="off",
                className=(
                    "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                    "aria-[invalid=true]:border-rose-300"
                ),
            ),
            button(
                self.submit_label,
                type="submit",
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                    "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                ),
                **bind(self.apply),
            ),
            className=(
                "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
            ),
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
