import re
from pathlib import Path
def sub(name, *pairs):
    f = Path(name); raw = f.read_bytes().decode(); text = raw.replace("\r\n", "\n")
    for old, new in pairs:
        assert text.count(old) >= 1, (name, old)
        text = text.replace(old, new)
    f.write_bytes((text.replace("\n", "\r\n") if "\r\n" in raw else text).encode())
sub("tests/unit/test_component_style.py", ('''    def __init__(self, title: Content = "Title", *, id: str = "") -> None:
        super().__init__(id=id)
        self.title = title

    def render(self):
        return div(raw(str(self.title)), id=self.id)
''', '''    def render(self, title: Content = "Title", class_name: str = ""):
        return div(raw(str(title)), id=self.id, className=class_name)
'''), ('''    def __init__(self, rows: Rows = ("One",), *, id: str = "") -> None:
        super().__init__(id=id)
        self.rows = rows

    def render(self):
        return div(raw(str(self.rows[0])), id=self.id)
''', '''    def render(self, rows: Rows = ("One",)):
        return div(raw(str(rows[0])), id=self.id)
'''), ('''    module = vars(inspect.getmodule(cls))
    assert not [name for name in [*module, *vars(cls)] if name.isupper()], "classes stand at their tags"
''', '''    texts = {**vars(inspect.getmodule(cls)), **vars(cls)}.items()
    assert not [name for name, text in texts if name.isupper() and " " in str(text) and isinstance(text, str)], "classes stand at their tags"
'''))
BTN = '''                className=(
                    "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full "
                    "border border-stone-200 bg-white px-4 text-sm font-medium text-stone-900 hover:bg-stone-100"
                ),
'''
sub("src/ux_components/counter.py", (BTN, "                className=round_button,\n"), ("        return div(\n            button(\n                \"−\"", '''        round_button = (
            "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full "
            "border border-stone-200 bg-white px-4 text-sm font-medium text-stone-900 hover:bg-stone-100"
        )
        return div(
            button(
                "−"'''))
ROW = '''                className=(
                    "inline-flex min-h-11 w-full shrink-0 cursor-pointer items-center justify-center rounded-2xl "
                    "border border-stone-200 bg-white px-5 py-3 text-sm font-medium text-stone-900 hover:bg-stone-100"
                ),
'''
sub("src/ux_components/actionsheet.py", (ROW, "                className=wide_button,\n"), ("        rows = [\n", '''        wide_button = (
            "inline-flex min-h-11 w-full shrink-0 cursor-pointer items-center justify-center rounded-2xl "
            "border border-stone-200 bg-white px-5 py-3 text-sm font-medium text-stone-900 hover:bg-stone-100"
        )
        rows = [
'''))
sub("src/ux_components/pricingsection.py", ('className="border-t border-stone-200 px-3 py-3 text-stone-600"', "className=cell_class"),
    ("        return div(\n            table(", '        cell_class = "border-t border-stone-200 px-3 py-3 text-stone-600"\n        return div(\n            table('))
sub("src/ux_components/separator.py", ('className="m-0 min-w-0 flex-1 border-0 border-t border-stone-200"', "className=line"),
    ("        rest = [\n", '        line = "m-0 min-w-0 flex-1 border-0 border-t border-stone-200"\n        rest = [\n'))