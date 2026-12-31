"""Form fields — the remaining 99% of inputs.

Signup / a form in steps / typeahead live in ``forms.py``. This file is every other
control a product actually ships:

    one choice, several      keys in MorphState (per visitor)
    combobox                 open, query and value MorphState
    date                     a day such as 2026-08-26 in MorphState
    files                    sent to a route of the app, never held here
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
from ux_components.combobox import Combobox
from ux_components.datepicker import DatePicker
from ux_components.fieldset import Fieldset
from ux_components.fileupload import FileUpload
from ux_components.limitednote import LimitedNote
from ux_components.multiselect import MultiSelect
from ux_components.otp import Otp
from ux_components.passwordfield import PasswordField
from ux_components.slider import Slider


def demo() -> None:
    app = App.boot("Fields")
    app.add(
        Fieldset,
        MultiSelect,
        Combobox,
        DatePicker,
        FileUpload,
        Slider,
        Otp,
        PasswordField(on_save=lambda password: None),
        Autosave(on_save=lambda text: None),
        LimitedNote(on_save=lambda text: None),
    )
    print("one", app.dispatch("fieldset.choose", key="two"))
    print("several", app.dispatch("multiselect.choose", key="two"))
    print("combo", app.dispatch("combobox.choose", key="two"))
    print("date", app.dispatch("datepicker.choose", day="2026-08-26"))
    print("slider", app.dispatch("slider.set_value", value=75))
    print("pass", app.dispatch("passwordfield.save", password="held for the app"))
    print("auto", app.dispatch("autosave.save", text="draft"))
    print("note", app.dispatch("limitednote.save", text="hello"))
    strict = App.boot("Fields", strict_caps=True)
    strict.add(Otp)
    try:
        strict.dispatch("otp.verify")
        print("UNEXPECTED verify")
    except Exception as exc:
        print("Cap Law:", type(exc).__name__)


if __name__ == "__main__":
    demo()
