"""Who is signed in, with links and a button to sign out.

State: none. Caps: ``auth.logout`` on ``sign_out``.
A11y (APG Disclosure): the button says if the panel is open. Tab goes from one entry to the next.
It is the browser's own popover: Escape or a click outside closes it, and the next page starts with it closed.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, a, action, bind, button, div, sign_out, span


class UserMenu(Component):
    def render(
        self,
        name: str | Callable[[], str] = "Name",
        email: str | Callable[[], str] = "",
        items: Sequence[tuple[str, Content]] = (("#one", "One"), ("#two", "Two")),
        sign_out_label: Content = "Sign out",
        on_sign_out: Callable[[], None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``name`` and ``email``: a function for the visitor of this request, such as one that asks ``current_user()``.

        ``items``: (address, what the link shows). The button signs out of the whole app with ``sign_out()``.
        ``on_sign_out()`` runs before that. With an AuthenticationMiddleware of your own ``sign_out()`` fails:
        sign out there, and do not use this component. It needs the Cap ``auth.logout``.
        """
        menu_id = f"{self.id}-menu"
        name = self.name() if callable(self.name) else self.name
        email = self.email() if callable(self.email) else self.email
        return div(
            button(
                span(
                    name[:1].upper(),
                    className=(
                        "flex h-8 w-8 items-center justify-center rounded-full bg-stone-800 text-xs font-semibold "
                        "text-stone-50"
                    ),
                    aria_hidden="true",
                ),
                span(name, span(email, className="block text-xs text-stone-500") if email else ""),
                type="button",
                className=(
                    "flex min-h-11 w-full cursor-pointer items-center gap-3 rounded-2xl "
                    "border border-stone-200 bg-stone-50 px-3 py-1.5 text-left text-sm"
                ),
                popovertarget=menu_id,
            ),
            div(
                *[
                    a(
                        shown,
                        href=href,
                        className=(
                            "flex min-h-11 items-center rounded-xl px-3.5 text-sm text-inherit no-underline "
                            "hover:bg-stone-100"
                        ),
                    )
                    for href, shown in items
                ],
                button(
                    sign_out_label,
                    type="button",
                    className=(
                        "flex min-h-11 cursor-pointer items-center rounded-xl border-0 "
                        "bg-transparent px-3.5 text-left text-sm text-rose-700 hover:bg-rose-50"
                    ),
                    **bind(self.sign_out),
                ),
                id=menu_id,
                className=(
                    "m-auto w-[anchor-size(width)] flex-col [position-anchor:auto] [position-area:bottom_center] "
                    "supports-[position-area:bottom]:m-0 supports-[position-area:bottom]:mt-1.5 "
                    "rounded-2xl border border-stone-200 bg-white p-1.5 text-stone-900 shadow-lg open:flex"
                ),
                popover="auto",
            ),
            id=self.id,
            className=class_name or "w-full max-w-72 text-stone-900",
            **(attrs or {}),
        )

    @action(caps=("auth.logout",))
    def sign_out(self):
        if self.on_sign_out:
            self.on_sign_out()
        return sign_out()
