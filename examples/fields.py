"""Form fields — the remaining 99% of inputs.

Signup / a form in steps / typeahead live in ``forms.py``. This file is every other
control a product actually ships:

    radio / checkbox set     names in MorphState (per visitor)
    combobox                 open, query and value MorphState
    date                     named window MorphState; ISO string MorphState
    file drop                filenames MorphState (per visitor)
    slider                   value MorphState (per visitor)
    OTP                      posted digits, never stored; verify is a Cap
    password reveal          in the browser alone; password never stored
    autosave                 the text of the app, saved after a pause
    limited note             length derived from MorphState text

Channel's session plane refuses a ``Quantity``. Money and stock live in a
Host DB; session holds references (skus) and visitor input.

Validation is public. The verb that *creates / charges / verifies identity*
is Cap-protected.

Run:
  PYTHONPATH=src:. python examples/fields.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.autosave import Autosave
from ux_components.choicegroup import ChoiceGroup
from ux_components.combobox import Combobox
from ux_components.datefield import DateField
from ux_components.filedrop import FileDrop
from ux_components.limitednote import LimitedNote
from ux_components.otpgate import OtpGate
from ux_components.passwordfield import PasswordField
from ux_components.sliderfield import SliderField


def demo() -> None:
    app = App.boot("Fields")
    app.add(
        ChoiceGroup,
        Combobox,
        DateField,
        FileDrop,
        SliderField,
        OtpGate,
        PasswordField(on_save=lambda password: None),
        Autosave(on_save=lambda text: None),
        LimitedNote(on_save=lambda text: None),
    )
    print("finish", app.dispatch("choices.set_finish", key="wax"))
    print("combo", app.dispatch("combobox.choose", key="two"))
    print("date", app.dispatch("datefield.set_window", key="week"))
    print("file", app.dispatch("filedrop.add", name="linen.jpg"))
    print("slider", app.dispatch("slider.set", n="75"))
    print("pass", app.dispatch("passwordfield.save", password="held for the app"))
    print("auto", app.dispatch("autosave.save", text="draft"))
    print("note", app.dispatch("limitednote.save", text="hello"))
    strict = App.boot("Fields", strict_caps=True)
    strict.add(OtpGate)
    try:
        strict.dispatch("otpgate.verify")
        print("UNEXPECTED verify")
    except Exception as exc:
        print("Cap Law:", type(exc).__name__)


if __name__ == "__main__":
    demo()
