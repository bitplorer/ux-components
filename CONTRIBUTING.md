# Contributing

```bash
python3.14 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

The browser tests need Chrome 155 or newer. They fail without it; they do not skip.

- One component is one file in `src/ux_components/`, with a row in `catalog.py` or `_ports.py`.
- A component imports from `ux_compose`, never from `ux_channel`.
- `pyproject.toml` pins ux-compose at one commit. A change that needs a newer one moves the pin, on both lines, in the same pull request.
- CI installs only PyPI releases that are at least 14 days old.
- Work in a branch; never commit to `main` directly.

## How a component is written

Read `src/ux_components/badge.py` (short) and `dialog.py` (opens, asks, does something) first. `tests/unit/test_component_style.py`
checks what a test can check. `tests/to_convert.txt` has the components that are still in the old style.

**Inputs** are the parameters of `__init__`, and nothing else is: no class constant, no `render` parameter, no subclass needed.

```python
class Badge(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        value: str = "one",
        label: str = "Badges",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex flex-wrap gap-2",
        class_item: str = "rounded-full px-3 text-xs aria-pressed:bg-stone-900",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what the chip shows). ``on_change(key)``: a text that it returns is a notice."""
        super().__init__(id=id)
        self.items = items
        ...
```

- **Order:** what it shows, the start value, labels, `on_...`, then `*`, `id`, `class_name`, `class_<part>`, `attrs`.
- **Names:** `items`, `value`, `title`, `body`, `label` (also for a screen reader), `<what>_label` for a button, `empty`, `trigger`,
  `key` for one of the items. `on_change` for a value, `on_<action>` for a deed.
- **Defaults** are neutral ("One", "Title") and cannot be changed by a page: a tuple, not a list. What the app gives is used as
  it is, also an empty list.
- **`Content`** is the type of what is shown: a text, a tag or a component. A text is escaped. An attribute such as `aria-label` is `str`.
- **Data that is not the same for everybody** is a function, `rows=my_rows`. It runs at each paint. One object serves all visitors.
- **`on_...`** does the work of the app. Without it, say that nothing was done; never a success. If it gets an id from the request,
  the docstring says that the app has to check it.
- **No demo:** no kicker, no explaining text, no card around it.

**State.** Two questions:

| | The visitor's own | Everybody's |
|---|---|---|
| The page shows it | `MorphState(start)` | `MorphState(start, shared=True)` |
| The page does not show it | `RefState(start)` | `RefState(start, shared=True)` |

- What is never changed by an action is an input, not a state. What can be worked out is worked out in `render`.
- An action assigns a new value, `self.items = [*self.items, new]`. Any other attribute, or a change in place, raises.
- A change is painted by itself. `return notify("Saved")` adds a notice, `update_with(self, plan)` adds motion. No `dirty` flag.

**What a visitor sends has a limit.** Every value that arrives in an action and is kept is cut, compared with what the app
gave, or refused by its form. `validate=lambda v: str(v)[:200]` on the field cuts it. A key is compared with `items`. A list has a longest length. A text that only the
app writes is an input, never a parameter of an action. Codes and passwords are arguments and never a state.
`tests/security/test_visitor_text_limits.py` tries every action, and is not changed in a batch.

**Actions and buttons:** `@action` without brackets if no right is needed, and `**bind(self.choose, key=key)`. The text of an icon
button is in `aria-label`. What the visitor types is in a `post_form`, so that it works without a script.

**A form with rules** (ux-valio): a rule that is the same for every use stands in the form class. One that depends on an input, such
as `max_items`, stands in the action: `raise ValidationError(..., fields={"tag": ...})`.

**The docstring of the file:** one line what it is, then `State:`, `Caps:` and `A11y:` with the APG pattern. The docstring of `__init__` says only what
a name and a type do not say.

**Tests:** `tests/components/test_<name>.py`. One call, `check_inputs(Badge, ...)`, covers all inputs. Then the behaviour: each
`on_...`, an unknown key, and what this component can do.

**A batch** changes only its own component files, their tests in `tests/components/`, and its own names in `tests/to_convert.txt`. Not
`catalog.py`, not `__init__.py`. If an older test names a component and fails, move that case to the test of the component.
Say in the pull request if you have not seen the look.
