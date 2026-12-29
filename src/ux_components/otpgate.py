"""OtpGate — Identity check. Verify is Cap-protected and checks the posted digits; they are never stored.

Ported from the ``fields`` example module (spec §4); this module is canonical and the example imports it.
"""
from __future__ import annotations

import logging

from ux_compose import (
    Component,
    MorphState,
    ValidationError,
    action,
    notify,
    update_with,
    div,
    h2,
    p,
    header,
    post_form,
    button,
    control,
    input_,
)

from ux_compose.author import act, mark_dirty, status

logger = logging.getLogger(__name__)


class OtpGate(Component):
    """Identity check. Verify is Cap-protected and reads the posted code only.

    The digits are never stored. Crossing the gate spends authority.
    Copy or subclass, and write ``on_verify()``. Until then every code is refused.
    """

    id = "otpgate"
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

    def render(self):
        kids = (
            header(
                p("Digits never stored · verify is a Cap", className="kicker"),
                h2("OTP gate", className="widget-title"),
            ),
            p("Four digits. Checked once, never stored.", className="lede"),
            post_form(
                input_(
                    type="text",
                    name="code",
                    value="",
                    placeholder="4 digits",
                    className="field",
                    autocomplete="one-time-code",
                ),
                button("Verify (Cap)", type="submit", className="btn-primary", **control("otpgate.verify")),
                className="stack",
            ),

            div(
                act("otpgate.reset", "Clear", kind="text"),
                className="row-actions",
            ),
            status("Gate open.", kind="ok") if self.ok else p(""),
        )
        return div(*kids, id=self.id, className="widget")

    @action(caps=())
    def reset(self):
        self.ok = False
        mark_dirty(self)
        return update_with(self)

    @action(caps=("auth.verify",))
    def verify(self, code: str = ""):
        digits = "".join(ch for ch in str(code or "") if ch in "0123456789")[:4]  # this request only
        self.ok = False
        if len(digits) != 4:
            raise ValidationError("Check the code", fields={"code": "Enter all four digits."})
        refused = self.on_verify(digits)
        if refused is not None:
            raise ValidationError("Check the code", fields={"code": refused or "This code is not valid."})
        self.ok = True
        mark_dirty(self)
        return update_with(self, extra_ops=[notify("verified")])


__all__ = ["OtpGate"]
