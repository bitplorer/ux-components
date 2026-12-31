# ux-components

More than 100 ready-made components for [ux-compose](https://github.com/bitplorer/ux-compose):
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

To see them all, in light and dark, clone this repository and run `uxcompose serve dev` in `apps/gallery`.

## Colors, light and dark

The components name their colors, such as `bg-surface` and `text-ink`. Each name has a light and a dark color, all in
[`theme.css`](src/ux_components/theme.css). `uxcompose build` and `serve dev` take that file along. To set your own, write it in `assets/css/input.css`:

```css
@theme {
  --color-accent: light-dark(#1d4ed8, #93c5fd);     /* the main button, what is chosen: light, dark */
  --color-on-accent: light-dark(#ffffff, #0b1220);  /* the text on it */
}
```

The file also shows when a button or field is disabled, pressed, waits for the answer or has a wrong value, also in what your app writes itself.
CSS of your app that stands in no `@layer` wins over that.

A page is dark where its `color-scheme` says so. Without one it stays light. These lines follow the device, and what the visitor chose with
`ThemeSwitch` or `set_theme`:

```css
:root { color-scheme: light dark; }
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"] { color-scheme: dark; }
```

## Browsers

`light-dark()` needs Chrome and Edge 123, Safari 17.5 or Firefox 120.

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
