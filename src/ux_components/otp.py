"""Drop-in OTP — verify checks the posted six digits and never stores them.

Host seam: constructor slots or a subclass. ``render(slot=...)`` is for that render only.
Accepted: (none — ``shell`` only); ``shell`` (bool; ``False`` renders only the interactive unit, no demo kicker/title/lede card).
Instance attrs win over class consts.
Style: edit the ``class_*`` Tailwind strings. No companion CSS.
"""

from __future__ import annotations

import logging

from ux_compose.component import Component
from ux_compose.arrange import arrange_slots, wrap_in_card
from ux_compose.arrange import build_heading
from ux_compose import (
    MorphState,
    ValidationError,
    action,
    bind,
    notify,
    update_with,
    button,
    div,
    post_form,
    h2,
    input_,
    label,
    p,
    span,
)

logger = logging.getLogger(__name__)


class Otp(Component):
    """One-time code. ``verify`` checks the posted digits; they are never stored.

    Copy or subclass, and write ``on_verify()``. Until then every code is refused.
    """

    id = "otp"
    _SEAMS = {}

    class_card = (
        "[grid-area:card] self-start relative mx-auto flex w-full max-w-md flex-col gap-4 rounded-3xl border "
        "border-stone-200 bg-white p-8 text-stone-900 shadow-sm"
    )
    class_kicker = "text-xs font-medium uppercase tracking-widest text-stone-400"
    class_title = "m-0 font-serif text-2xl font-semibold tracking-tight"
    class_lede = "m-0 text-sm leading-relaxed text-stone-500"
    class_label = "text-sm font-medium"
    class_form = (
        "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs "
        "[&_[role=alert]]:text-rose-600"
    )
    class_input = (
        "w-full min-h-14 rounded-2xl border border-stone-200 bg-stone-50 "
        "px-4 text-center font-mono text-2xl tracking-[0.4em] text-stone-900 "
        "outline-none focus:border-stone-400 focus:bg-white focus:ring-2 "
        "focus:ring-stone-900/10 aria-[invalid=true]:border-rose-300"
    )
    class_submit = (
        "min-h-11 w-full cursor-pointer rounded-full border-0 bg-stone-800 "
        "px-5 text-sm font-semibold text-stone-50 hover:bg-stone-700"
    )
    class_ok = "flex flex-col items-center gap-2 py-4 text-center"
    class_mark = (
        "flex h-12 w-12 items-center justify-center rounded-full bg-emerald-50 "
        "text-xs font-semibold uppercase tracking-widest text-emerald-700"
    )
    class_btn_ghost = (
        "mt-4 inline-flex min-h-11 cursor-pointer items-center justify-center "
        "rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
        "text-stone-900 hover:bg-stone-100"
    )

    ok = MorphState(False)
    dirty = MorphState("idle")

    def on_verify(self, code: str) -> str | None:
        """Host seam. Return None to accept, or an error string. Any other value refuses too.

        Compare *code* with the one your app sent to this visitor. Your app also
        limits the tries and how long a code is good: the card does neither.
        Until this is written every code is refused.
        """
        logger.warning("%s.on_verify() is not written, so no code is accepted", type(self).__name__)
        return "Checking codes is not set up yet."

    @staticmethod
    def _digits(raw) -> str:
        return "".join(c for c in str(raw or "") if c in "0123456789")[:6]

    def _mark_dirty(self):
        self.dirty = "b" if self.dirty == "a" else "a"

    def render(self, *, shell=None, **slots):
        arrange_slots(self, seams=getattr(self, '_SEAMS', {}), shell=shell, **slots)
        if bool(self.ok):
            return wrap_in_card(self,
                div(
                    span("Ok", className=self.class_mark),
                    h2("Code accepted", className=self.class_title),
                    p("The Cap was spent. The secret is cleared.", className=self.class_lede),
                    button(
                        "Try another",
                        type="button",
                        className=self.class_btn_ghost,
                        **bind(self.reset),
                    ),
                    className=self.class_ok,
                ),
                id=self.id,
                className=self.class_card,
                data_ok="1",
            )
        return wrap_in_card(self,
            post_form(
                label("One-time code", className=self.class_label, html_for="otp-code"),
                input_(
                    type="text",
                    name="code",
                    id="otp-code",
                    value="",
                    maxlength="6",
                    inputmode="numeric",
                    autocomplete="one-time-code",
                    placeholder="••••••",
                    className=self.class_input,
                ),
                button(
                    "Verify",
                    type="submit",
                    className=self.class_submit,
                    **bind(self.verify),
                ),
                id="otp-form",
                className=self.class_form,
            ),
            id=self.id,
            className=self.class_card,
            heading=build_heading("Verify", "Enter the code", "Six digits. Checked once, never stored.", owner=self),
        )

    @action(caps=("auth.otp",))
    def verify(self, code: str = ""):
        digits = self._digits(code)  # this request's code only; never stored
        self.ok = False
        if len(digits) != 6:
            raise ValidationError("Check the code", fields={"code": "Enter all six digits."})
        refused = self.on_verify(digits)
        if refused is not None:
            raise ValidationError("Check the code", fields={"code": refused or "This code is not valid."})
        self.ok = True
        self._mark_dirty()
        return update_with(self, extra_ops=[notify("Code accepted")])

    @action(caps=())
    def reset(self):
        self.ok = False
        self._mark_dirty()
        return update_with(self)
