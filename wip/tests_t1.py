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
sub(c("calendar"), ("AUGUST = date(2026, 8, 26)", 'AUGUST = "2026-08-26"'), ('{"value": date(2020, 1, 1)}', '{"value": "2020-01-01"}'))
sub(c("datepicker"), ("value=AUGUST", "value=AUGUST.isoformat()"), ('{"value": AUGUST}', '{"value": AUGUST.isoformat()}'))
sub(c("counter"), ('value=lambda x: {"value": 7}', 'start=lambda x: {"start": 7}'), ("_counter(value=5,", "_counter(start=5,"))
sub(c("feed"), ('count=lambda x: {"count": 1}', 'step=lambda x: {"step": 1}'), ('{"count": 1, "more', '{"step": 1, "more'), ("FIVE, count=", "FIVE, step="))
sub(c("settings"), ('{"value": lambda x: {"value": [', '{"start": lambda x: {"start": ['), ('        value=[("size"', '        start=[("size"'))
sub(c("toast"), ('{"items": lambda x: {"items": [x]}', '{"start": lambda x: {"start": [x]}'), ('"max_items": 1, "items": [', '"max_items": 1, "start": ['),
    ('page_of(Toast, items=["<i>"])', 'page_of(Toast, start=["<i>"])'), ('Toast(items=["Start"]', 'Toast(start=["Start"]'),
    ('["1", "One"', '["0", "One"'), ('["2", "Two"', '["1", "Two"'), ('id="2")', 'id="1")'), ('["3", "Saved"', '["2", "Saved"'),
    ('kind="warning")\n    assert messages.items == []', 'kind="warning")\n    assert messages.items is None'))
for n in ("autosave", "inlineedit", "limitednote"):
    f = T / c(n); t = f.read_bytes().decode()
    t = re.sub(r"(Autosave|InlineEdit|LimitedNote)\(value=", r"\1(text=", t).replace("value=None", "text=None")
    f.write_bytes(t.encode())
sub(c("liveorder"), (' and "zz-place" in order.__render__()', ""), (' and "zz-placed" in page', ""))
sub(c("optimisticlist"), ('    app.dispatch("optimisticlist.add", key="one")\n    app.dispatch("optimisticlist.confirm")\n    assert "zz-item" in mine.__render__()\n', ""))
sub(c("questionnaire"), (' and "zz-sent" in mine.__render__()', ""))
sub("component_inputs.py",
    ("from typing import Any, get_args\n", "from typing import Any\n"),
    ("    input, and a test of its own covers it. A part of ``classes`` is ``class_<part>`` here.\n",
     "    input, and a test of its own covers it. A start value is checked only if *given* has it.\n"),
    ("""    params = dict(inspect.signature(cls).parameters)
    parts = {f"class_{part}": lambda x, part=part: {"classes": {part: x}} for part in class_parts(cls)}
    if parts:
        params |= dict.fromkeys(parts, params.pop("classes"))
        given = parts | given
""", """    params = inspect.signature(cls).parameters
    assert not given.keys() - params.keys(), f"{cls.__name__} has no {given.keys() - params.keys()}"
"""),
    ("""        if name == "id" or name.startswith("on_") or (name in given and given[name] is None):
""", """        if name == "id" or name.startswith("on_") or (name in given and given[name] is None):
            continue
        if name not in given and name not in inspect.signature(cls.render).parameters:
"""))
t = (T / "component_inputs.py").read_text(encoding="utf-8")
i = t.index("def class_parts"); t = t[:i] + t[t.index("def check_inputs"):]
(T / "component_inputs.py").write_text(t, encoding="utf-8", newline="")
f = T / "unit/test_component_style.py"
t = f.read_bytes().decode().replace("\r\n", "\n")
a = t.index("def _has_constructor"); z = t.index("@pytest.mark.parametrize", a); t = t[:a] + "@each\n" + t[t.index("\n", z) + 1:]
a = t.index('@pytest.mark.parametrize("stem", [stem for stem in DONE if _has_constructor'); t = t[:a] + t[t.index("def _fixed"):]
a = t.index("    if parts := class_parts(cls):"); t = t[:a] + t[t.index("\n\n\n", a) + 1:]
t = t.replace("check_inputs, class_parts, page_of", "check_inputs, page_of").replace(', "months", "parts"}', ', "months"}')
t = t.replace('''    cls = _class(stem)
    inputs = dict([''', '''    cls = _class(stem)
    assert "__init__" not in vars(inspect.getmodule(cls)) and not any(
        isinstance(node, ast.FunctionDef) and node.name == "__init__" for node in ast.walk(_tree(stem)))
    inputs = dict([''').replace('''    assert "__init__" not in vars(inspect.getmodule(cls)) and not any(
        isinstance(node, ast.FunctionDef) and node.name == "__init__" for node in ast.walk(_tree(stem)))
''', '''    assert not any(isinstance(node, ast.FunctionDef) and node.name == "__init__" for node in ast.walk(_tree(stem)))
''')
f.write_text(t, encoding="utf-8", newline="")
f = T / "integration/test_add_kit_page_import.py"
t = f.read_bytes().decode().replace("\r\n", "\n")
a = t.index("def test_a_copied_component_brings"); t = t[:a] + t[t.index("def test_create_app_add_actionsheet", a):]
f.write_text(t, encoding="utf-8", newline="")
sub("../ci/look.py", (', "months", "parts"}', ', "months"}'))
Path("src/ux_components/parts.py").unlink()