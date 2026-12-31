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

**Inputs** are the parameters of `render`, each with a default. A component has no `__init__` and no class constant, and an app needs no subclass.
ux-compose keeps what the app gave, so an action reads it as `self.items`, and paints the component again with it.

```python
class Badge(Component):
    value = MorphState("one")

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        label: str = "Badges",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the chip shows). ``on_change(key)``: a text that it returns is a notice."""
        chips = [
            button(shown, className="rounded-full px-3 text-xs aria-pressed:bg-accent ...", ...)
            ...
        ]
        return div(
            *chips, id=self.id, className=class_name or "flex flex-wrap gap-2", role="group", aria_label=label, **(attrs or {})
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
```

The outer tag always has these three: `id`, `className=class_name or "..."` and `**(attrs or {})`.

**A state** is what a visitor changes. It is no parameter of `render`, and the app can still give its start value:
`Badge(value="two")`. It is given as the state keeps it: a day is `"2026-08-26"`. An input never has the name of a state. If an
input says how the state starts, as `start` in Counter, the state is `None` until the visitor changes it, and one method reads
the input until then.

**Classes** stand in `render`, at their tag. An app can replace those of the outer tag, with `class_name`. Who wants another look
inside copies the component into the app with `uxcompose add`, and changes it there. A long class string that two tags need is a local
variable of `render`, such as `wide_button`.

**Colors** have the 13 names of `src/ux_components/theme.css`: `bg-surface`, `text-ink`, `border-line`. Never `bg-white` or `text-stone-600`, and no `dark:`:
each name has its dark color. A field has `border-edge`, all else `border-line`. On `bg-accent` stands `text-on-accent`. In a row with `bg-soft` a button
without a color of its own gets `hover:bg-line`. A part that is dark in both, as Hero, has `scheme-dark`. `tests/unit/test_theme_css.py` checks it.

**Sides** are `start` and `end`, for pages from right to left: `text-start`, `ms-2`, `ps-4`, `end-0`, not `text-left` or `right-0`.

**States** that look the same in each component stand in `theme.css` too: disabled, pressed, waiting for the answer, a wrong value, and what is
chosen in forced colors. A component only sets the attribute, such as `aria_disabled="true"`, and has no `disabled:` class of its own. The ring of
the focus is that of the browser.

- **Order:** what it shows, labels, `on_...`, `class_name`, `attrs`.
- **Names:** `items`, `value`, `title`, `body`, `label` (also for a screen reader), `<what>_label` for a button, `empty`, `trigger`,
  `key` for one of the items. `on_change` for a value, `on_<action>` for a deed.
- **Defaults** are neutral ("One", "Title") and cannot be changed by a page: a tuple, not a list. What the app gives is used as
  it is, also an empty list.
- **`Content`** is the type of what is shown: a text, a tag or a component. A text is escaped. What goes into an attribute, such as
  `aria-label`, is `str`. So `label` is `str` in Badge and `Content` in TagsInput, where it is a `<label>`.
  What one paint shows in several places, such as a separator, is `str` too: a tag can stand in one place only.
- **Data of the app** (orders, comments, stock) is an input. If it changes, or is not the same for everybody, the app gives a
  function, `rows=my_rows`. It runs at each paint, since one object serves all visitors. For a list, `rows() if callable(rows) else rows`.
  For a `Content`, `isroutine(title)`: a tag is callable too.
- **`on_...`** does the work of the app. Without it, say that nothing was done; never a success. If it gets an id from the request,
  the docstring says that the app has to check it. An input that is a function and gets such an id has to check it too. The docstring
  also says which Cap the action needs, or that it needs none: then every visitor can run it. A subclass gives `on_...`, or a check
  such as `available`, to the constructor or as a default of its own `render`. Given only in `super().render(...)`, the action does not see it. To refuse, `on_...` raises
  `ValidationError("...", fields={...})`, and the `post_form` shows it. A plain button shows only the message.
- **A click says what the visitor wants, not "the other one":** `bind(self.show, on=not self.open)` and `def show(self, on: bool = True)`, never
  `self.open = not self.open`. The page of the click may be old. Doing it twice has the same result as doing it once, and a deed that
  must run once (`on_finish`) runs only in the step that the page showed.
  If there is nothing to do (it is so already, the key is unknown), `return update_with(self)` and call no `on_...`: this paints the old page again.
  `None` paints only if a state changed. Where each press is meant to count, as "+1" in Counter or "add another", the second press is
  a second wish: the action says so with the docstring "Each press counts." If that is not what the visitor means, it needs the value.
  If the app holds what a deed changes (`on_move`), the component sees that it is done only in the data of the app. The docstring then
  says "The app keeps it.", and a test of its own shows that the second press calls nothing. An action that adds something with
  each call may not say so.
- **A deed carries what its button showed.** The visitor may have gone on in another tab, and the state is the same for both:
  `bind(self.confirm, id=self.target)`. The action does it only if this is still open and still the same. If it is closed, `return update_with(self)`
  paints the old page again. If it is another one, `return update_with(self, extra_ops=[notify("This has changed, look again.")])`.
  What a button carries keeps its type, so write `on: bool` or `page: int`: anything else is refused before the action runs.
  For several things, compare one text: `shown=str(sorted(keys))`, as in `table.py`.
- **A deed on what the visitor has just chosen in a field carries no `shown`** (Send): it takes the state. Who chooses and presses at once
  has a button from before the choice, but ux-channel sends the change of a field first and waits for it. A choice made with a button
  has no such order: the deed can overtake it. So the deed then does only what has arrived, and the rest stays open. `shown` stays where
  a wrong set does harm: it deletes or drops something, or it costs money.
- **A button with nothing to do after its own press stays**, with `aria_disabled="true"` and without `bind`. `disabled`, or taking it away,
  loses the focus.
- **Signing out always runs**, also from an old page or a closed panel. Refused, the visitor would stay signed in after pressing "Sign out".
  So the rule above does not hold for an action with only the Cap `auth.logout`.
- **Ask the app first, then remember.** An action checks what it got, calls `on_...`, and changes the state after that. The app can refuse
  by raising, and a state that was changed before would stay. So `on_change` gets the new value, while the component still has the old one.
- **Old names** go without a replacement: constants, hooks to override, slots of `render`. The names of the rights (`caps=`) stay. A class from
  a stylesheet of its own (`kanban-col`) becomes Tailwind text at its tag.
- **No demo:** no kicker, no explaining text, no card around it.

**State.** Two questions:

| | The visitor's own | Everybody's |
|---|---|---|
| The page shows it | `MorphState(start)` | `MorphState(start, shared=True)` |
| The page does not show it | `RefState(start)` | `RefState(start, shared=True)` |

- **The normal case is the left column**: what is open, chosen or typed. `shared=True` is only for what this component itself keeps for
  everybody, with no app behind it, such as who is present. If the app has the data, it is an input and `on_...` changes it.
- What is never changed by an action is an input, not a state. What can be worked out is worked out in `render`.
- A tuple that a state keeps comes back as a list in the next request. Compare `value == tuple(self.value)`. A test sees this only with
  two real requests (`browser_post`), not with `dispatch`.
- An action assigns a new value, `self.items = [*self.items, new]`. Any other attribute, or a change in place, raises.
- A change is painted by itself. `return notify("Saved")` adds a notice, `update_with(self, plan)` adds motion. No `dirty` flag.

**What a visitor sends has a limit.** Every value that arrives in an action and is kept, or given to `on_...`, is one of these:

- A text is cut: `validate=lambda v: str(v)[:200]` on the field. `on_...` gets the cut value, never the raw one.
- An id is refused, since a cut one is another id: `if len(id) > 200: return update_with(self)`.
- A key is compared with `items`, and a form refuses by its rules.
- A list has a longest length.
- A text that only the app writes is an input, never a parameter of an action. Codes and passwords are arguments and never a state.

`tests/security/test_visitor_text_limits.py` and the end of `test_component_style.py` try every action, and are not changed in a batch.

**Actions and buttons:**

- `@action` without brackets if no right is needed, and `**bind(self.choose, key=key)`.
- The text of an icon button is in `aria-label`.
- A menu, a menubar, a listbox, a tablist and a toolbar get `data_channel_keys=True` on the tag with the `role`: ux-channel then moves the focus with
  the arrow keys. Write no `tabindex`: without the script Tab has to reach each. An item whose `bind` sends something else after a press needs
  an `id`, or it loses the focus.
- If a button is gone after its own press, return `focus(id)` of the one in its place with the update, as `consent.py` does.
- One choice out of a few that are all in view is `radios()` of `ux_components.radios`, as in `togglegroup.py`: native radio buttons, with their keys
  from the browser. The look is `has-checked:` and `has-focus-visible:` in the classes of the item.
- What leads to another page is a link: `items` as (address, text), painted as `<a href=...>`.
  A menu of links is not a state, or it would still be open on the next page: `popover="auto"` on the panel and `popovertarget` on its button.
- What opens over the page takes ids, closing and motion from `overlay()`, as `dialog.py` does. Other motion stays if it says what
  happened (it moved, it is new) and goes if it only decorates.
- What the visitor types is in a `post_form`, so that it works without a script.

**A form with rules** (ux-valio): a rule that is the same for every use stands in the form class. One that depends on an input, such
as `max_items`, stands in the action: `raise ValidationError(..., fields={"tag": ...})`.

**The docstring of the file:** one line what it is, then `State:`, `Caps:` and `A11y:` with the APG pattern. The docstring of `render` says only what
a name and a type do not say.

**Tests:** `tests/components/test_<name>.py`. One call, `check_inputs(Badge, ...)`, covers all inputs. Then the behaviour: each
`on_...`, and what this component can do. A deed with a target: the button of an old page. The style test covers each button pressed twice,
an unknown key, a deed with nothing open and a very long text.

**What the style test refuses:** `control`, `act`, `.ui`, `field`, `status`, `mark_dirty`, `optional_plan`, `arrange_slots`, `wrap_in_card`,
`build_heading`, a name in quotes in `bind`, a second import from `ux_compose`, any import from the libraries below it, and a second
component in a file.

**A batch** is one heading in `tests/to_convert.txt`. The last heading there has the doubles: nobody touches them. A batch changes only its own component files, their tests in `tests/components/`, and its own names in `tests/to_convert.txt`. Not
`catalog.py`, not `__init__.py`. If an older test names a component and fails, move that case to the test of the component.
Say in the pull request if you have not seen the look.
