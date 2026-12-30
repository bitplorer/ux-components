# ux-components

More than 130 ready-made components for [ux-compose](https://github.com/bitplorer/ux-compose):
login, dialog, menu, table, kanban and so on. Written in Python, styled with
Tailwind classes, no JavaScript of your own needed.

## Install

Python 3.14 or newer. Not on PyPI. Take `<commit>` from the
[list of commits](https://github.com/bitplorer/ux-components/commits/main):

```bash
pip install "ux-components[serve] @ git+https://github.com/bitplorer/ux-components.git@<commit>"
```

This brings ux-compose too, at the commit the components were tested with.

## Use

**Import a component** and give it your texts. `routes/news.py` is then a page at `/news`:

```python
from ux_components.popover import Popover


class News(Popover):
    id = "news"

    def __init__(self):
        super().__init__(title="Restock", body="Linen and oak land Thursday.", trigger="What's new")
```

**The start value of a state** is given by its name: `Badge(value="two")`. Each visitor begins with it. A component that can go
back to its start has the input `start`: `Counter(start=5)`.

In `requirements.txt` the `ux-components` line stands alone: remove the
`ux-compose` line, or pip finds two versions of it.

**Or own a copy.** The component becomes a file of your app, and later changes
here do not reach it:

```bash
pip install --no-deps "ux-components @ git+https://github.com/bitplorer/ux-components.git@<commit>"
uxcompose add dialog           # components/dialog.py
uxcompose add dialog --page    # and routes/dialog.py
uxcompose add --list
```

Your app then needs ux-compose only, so `requirements.txt` does not name ux-components.

To see them all, clone this repository and run
`uxcompose serve dev apps.atelier_studio.server:app`.

## Browsers

A menu of links, such as the one of `Navbar` on a phone, is the browser's own popover: Chrome and Edge 114, Safari 17, Firefox 125.
It stands at its button from Chrome and Edge 129, Safari 26 and Firefox 147. Before that it stands in the middle of the window.

`Popover(hover=True)` opens when the pointer or the focus rests on its button in Chrome and Edge 142. In any other browser it opens with a click.

## Where the behaviour lives

| What | Where |
|------|-------|
| The markup, the texts, the actions of a component | here, one file for each |
| `Component`, state, `bind`, forms, sign-in, `uxcompose` | [ux-compose](https://github.com/bitplorer/ux-compose) |
| What the browser does: Escape, a click outside, a password shown | [ux-channel](https://github.com/bitplorer/ux-channel) |

How a form's fields reach an action: [docs/reference/kit-posted-fields.md](docs/reference/kit-posted-fields.md).

## License

[MIT](LICENSE)
