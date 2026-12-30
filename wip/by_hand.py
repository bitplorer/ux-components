"""What to_render.py cannot decide: components that converted a start value in ``__init__``. Run it before convert.ps1.

    python by_hand.py TREE

A start value is given as the state keeps it. Where an input says how a state starts, the state is ``None`` until then.
"""
import sys
from pathlib import Path

TUPLES = {"accordion": ["open"], "comparetray": ["value"], "multiselect": ["value"], "tree": ["open"], "wishlist": ["value"]}
STARTED = '''        self.current = value
        self.value = None if callable(value) else value  # None: ask the app at each paint
'''
VALUE = '''        return self.current() if self.value is None else self.value
'''
NEW_VALUE = '''        if self.value is not None:
            return self.value
        return self.text() if callable(self.text) else self.text
'''
DAY = [
    ("        value: date | None = None,\n", '        value: str = "",\n'),
    ('self.value = value.isoformat() if value else ""', "self.value = value"),
]


def text_field(default):
    return [
        ("    value = MorphState(\"\")\n", "    value = MorphState(None)  # None: nothing was saved yet, so ``text`` is shown\n"),
        (f"        value: str | Callable[[], str] = {default},\n", f"        text: str | Callable[[], str] = {default},\n"),
        ("``value``: the text at the start", "``text``: the text at the start"),
        (STARTED, "        self.text = text\n"),
        (VALUE, NEW_VALUE),
        ("self.value = None if callable(self.current) else text", "self.value = None if callable(self.text) else text"),
    ]


EDITS = {
    **{name: [(f"self.{state} = tuple({state})", f"self.{state} = {state}") for state in states] for name, states in TUPLES.items()},
    "autosave": text_field('""'),
    "inlineedit": text_field('"Text"'),
    "limitednote": text_field('""'),
    "calendar": [
        *DAY,
        ("``value``: the day each visitor starts with. The", "``value``: the day each visitor starts with, such as ``\"2026-08-26\"``. The"),
    ],
    "datepicker": [
        *DAY,
        ("``value``: the day each visitor starts with. ``None`` for none, which shows ``placeholder``.",
         "``value``: the day each visitor starts with, such as ``\"2026-08-26\"``. Without one ``placeholder`` is shown."),
    ],
    "counter": [
        ("    value = MorphState(0)\n", "    value = MorphState(None)  # None: nobody pressed yet, so ``start`` holds\n"),
        ("        value: int = 0,\n", "        start: int = 0,\n"),
        ("``value``: where each visitor starts", "``start``: where each visitor starts"),
        ("        self.start = value\n        self.value = value\n", "        self.start = start\n"),
        ("            span(self.value, className", "            span(self._now(), className"),
        ("    def _set(self, value: int):\n",
         "    def _now(self) -> int:\n        return self.start if self.value is None else self.value\n\n    def _set(self, value: int):\n"),
        ("        if value == self.value:\n", "        if value == self._now():\n"),
        ("self._set(self.value + self.step)", "self._set(self._now() + self.step)"),
        ("self._set(self.value - self.step)", "self._set(self._now() - self.step)"),
    ],
    "feed": [
        ("        count: int = 10,\n", "        step: int = 10,\n"),
        ("``count``: how many", "``step``: how many"),
        ("        self.count = count\n        self.step = count\n", "        self.step = step\n"),
        ("    def _article(", "    def _seen(self) -> int:\n        return max(self.count, self.step)\n\n    def _article("),
        ("        items = self._items()\n        shown = [", "        items, seen = self._items(), self._seen()\n        shown = ["),
        ("enumerate(items[: self.count])", "enumerate(items[:seen])"),
        ("count=self.count + self.step)", "count=seen + self.step)"),
        ("if len(items) > self.count\n", "if len(items) > seen\n"),
        ("seen, there = self.count, len(", "seen, there = self._seen(), len("),
    ],
    "progress": [
        ("        value = self.value() if callable(self.value) else self.value\n",
         "        now = self.value() if callable(self.value) else self.value\n"),
        ("        if value is not None:\n            value = min(max(0, value), self.max)\n",
         "        if now is not None:\n            now = min(now, self.max) if now > 0 else 0\n"),
        ("{100 * value / self.max if", "{100 * now / self.max if"),
        ('{"value": str(value)}', '{"value": str(now)}'),
    ],
    "settings": [
        ("    value = MorphState(())\n", "    value = MorphState(None)  # None: nothing was chosen yet, so ``start`` holds\n"),
        ("        value: Sequence[tuple[str, str]] = (),\n", "        start: Sequence[tuple[str, str]] = (),\n"),
        ("``value``: (key of the setting", "``start``: (key of the setting"),
        ("        self.start = tuple(value)\n        self.value = self.start\n", "        self.start = start\n"),
        ("    def _known(self)", "    def _pairs(self) -> Sequence[tuple[str, str]]:\n        return self.start if self.value is None else self.value\n\n    def _known(self)"),
        ("self._key(setting, self.value)", "self._key(setting, self._pairs())"),
        ("{**dict(self.value), setting: key}", "{**dict(self._pairs()), setting: key}"),
        ("        self.value = self.start\n        return", "        self.value = None\n        return"),
    ],
    "toast": [
        ("    items = MorphState(())\n", "    items = MorphState(None)  # None: nothing came or went yet, so ``start`` holds\n"),
        ("        items: Sequence[str] = (),\n", "        start: Sequence[str] = (),\n"),
        ("``items``: the messages each", "``start``: the messages each"),
        ('        self.items = [[str(number), message, "success"] for number, message in enumerate(items)]\n        self.count = len(items)\n',
         "        self.start = start\n"),
        ("    def render(self):\n", '''    def _rows(self) -> Sequence[Sequence[str]]:
        if self.items is not None:
            return self.items
        return [[f"start{number}", message, "success"] for number, message in enumerate(self.start)]

    def render(self):
'''),
        ("for number, message, kind in self.items\n", "for number, message, kind in self._rows()\n"),
        ("items = [*self.items, [", "items = [*self._rows(), ["),
        ("[row for row in self.items if", "[row for row in self._rows() if"),
    ],
}

for name, edits in EDITS.items():
    file = Path(sys.argv[1], "src", "ux_components", f"{name}.py")
    raw = file.read_bytes().decode()
    text = raw.replace("\r\n", "\n")
    for old, new in edits:
        assert text.count(old) == 1, (name, old, text.count(old))
        text = text.replace(old, new)
    file.write_bytes((text.replace("\n", "\r\n") if "\r\n" in raw else text).encode())
print(len(EDITS), "prepared")