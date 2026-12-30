"""Who is signed in, with links and a button to sign out.

State: none. Caps: ``auth.logout`` on ``sign_out``.
A11y (APG Disclosure): the button says if the panel is open. Tab goes from one entry to the next.
It is the browser's own popover: Escape or a click outside closes it, and the next page starts with it closed.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, a, action, bind, button, div, sign_out, span


class UserMenu(Component):
    def __init__(
        self,
        name: str | Callable[[], str] = "Name",
        email: str | Callable[[], str] = "",
        items: Sequence[tuple[str, Content]] = (("#one", "One"), ("#two", "Two")),
        sign_out_label: Content = "Sign out",
        on_sign_out: Callable[[], None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-72 text-stone-900",
        class_trigger: str = (
            "flex min-h-11 w-full cursor-pointer items-center gap-3 rounded-2xl "
            "border border-stone-200 bg-stone-50 px-3 py-1.5 text-left text-sm"
        ),
        class_mark: str = (
            "flex h-8 w-8 items-center justify-center rounded-full bg-stone-800 text-xs font-semibold text-stone-50"
        ),
        class_email: str = "block text-xs text-stone-500",
        class_menu: str = (
            "m-auto w-[anchor-size(width)] flex-col [position-anchor:auto] [position-area:bottom_center] "
            "supports-[position-area:bottom]:m-0 supports-[position-area:bottom]:mt-1.5 "
            "rounded-2xl border border-stone-200 bg-white p-1.5 text-stone-900 shadow-lg open:flex"
        ),
        class_item: str = (
            "flex min-h-11 items-center rounded-xl px-3.5 text-sm text-inherit no-underline hover:bg-stone-100"
        ),
        class_sign_out: str = (
            "flex min-h-11 cursor-pointer items-center rounded-xl border-0 "
            "bg-transparent px-3.5 text-left text-sm text-rose-700 hover:bg-rose-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``name`` and ``email``: a function for the visitor of this request, such as one that asks ``current_user()``.

        ``items``: (address, what the link shows). The button signs out of the whole app with ``sign_out()``.
        ``on_sign_out()`` runs before that. With an AuthenticationMiddleware of your own ``sign_out()`` fails:
        sign out there, and do not use this component. It needs the Cap ``auth.logout``.
        """
        super().__init__(id=id)
        self.name = name
        self.email = email
        self.items = items
        self.sign_out_label = sign_out_label
        self.on_sign_out = on_sign_out
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_mark = class_mark
        self.class_email = class_email
        self.class_menu = class_menu
        self.class_item = class_item
        self.class_sign_out = class_sign_out
        self.attrs = attrs or {}

    def render(self):
        menu_id = f"{self.id}-menu"
        name = self.name() if callable(self.name) else self.name
        email = self.email() if callable(self.email) else self.email
        return div(
            button(
                span(name[:1].upper(), className=self.class_mark, aria_hidden="true"),
                span(name, span(email, className=self.class_email) if email else ""),
                type="button",
                className=self.class_trigger,
                popovertarget=menu_id,
            ),
            div(
                *[a(shown, href=href, className=self.class_item) for href, shown in self.items],
                button(self.sign_out_label, type="button", className=self.class_sign_out, **bind(self.sign_out)),
                id=menu_id,
                className=self.class_menu,
                popover="auto",
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action(caps=("auth.logout",))
    def sign_out(self):
        if self.on_sign_out:
            self.on_sign_out()
        return sign_out()
