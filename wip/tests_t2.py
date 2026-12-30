import re
from pathlib import Path
T = Path("tests")
def sub(name, *pairs):
    f = T / name
    raw = f.read_bytes().decode(); text = raw.replace("\r\n", "\n")
    for old, new in pairs:
        assert old in text, (name, old)
        text = text.replace(old, new)
    f.write_bytes((text.replace("\n", "\r\n") if "\r\n" in raw else text).encode())
c = lambda n: f"components/test_{n}.py"
sub(c("autosave"), ("    component.on_save = lambda text: None\n", ""), ("_save, text=None", "_save, on_save=lambda text: None, text=None"))
sub(c("limitednote"), ("    component.on_save = lambda text: None\n", ""), ("_saved, text=None", "_saved, on_save=lambda text: None, text=None"))
sub(c("checkoutflow"), ("    component.on_place = lambda address, key: None\n", ""), ("_placed, **FORM", "_placed, on_place=lambda address, key: None, **FORM"))
sub(c("coupon"), ("    component.on_apply = component.on_remove = lambda code: None\n", ""),
    ("_applied, **dict", "_applied, on_apply=lambda code: None, on_remove=lambda code: None, **dict"))
sub(c("login"), ("    component.on_signup = lambda name, email, password: None\n", ""),
    ("_new_account, submit", "_new_account, on_signup=lambda name, email, password: None, submit"))
sub(c("calendar"), ('day_of("2026-W35-3") == AUGUST', 'day_of("2026-W35-3") == day_of(AUGUST)'))
sub(c("toast"), ('"max_items": 1, "start"', '"max_items": 2, "start"'))
sub("component_inputs.py", ("A start value is checked only if *given* has it.\n", "A start value is checked only if *given* has it.\n    An ``on_...`` is given to every page as it is.\n"),
    ("    before = page_of(cls, show)\n", '    always = {name: given.pop(name) for name in [*given] if name.startswith("on_")}\n    before = page_of(cls, show, **always)\n'),
    ("page_of(cls, show, attrs=", "page_of(cls, show, **always, attrs="), ("page_of(cls, show, **inputs(", "page_of(cls, show, **always, **inputs("))
sub("unit/test_component_style.py", ("    cls = _class(stem)\n    doc = (cls.__init__ if _has_constructor(stem) else cls.render).__doc__ or \"\"\n", "    cls = _class(stem)\n    doc = cls.render.__doc__ or \"\"\n"))
sub("integration/test_add_kit_page_import.py", ("import pytest\n", ""))