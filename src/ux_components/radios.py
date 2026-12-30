"""One choice out of a few, as native radio buttons. For Rating, ThemeSwitch and ToggleGroup.

The arrow keys, Space and one Tab stop for the group come from the browser. A move with an arrow chooses. All radios
of a group are the same field with the same action, so Channel sends only the last of several quick moves.
"""

from collections.abc import Callable, Iterable

from ux_compose import Content, bind, button, input_, label, post_form


def radios(
    choose: Callable, choices: Iterable[tuple[str, Content, str | None]], value: str, class_item: str, submit_label: Content
):
    """``choose(key)`` runs after a choice. ``choices``: (key, what is shown, its name if that is not a text).

    The radio itself is hidden, so ``class_item`` has to show ``has-checked:`` and ``has-focus-visible:``.
    The button is for a browser without the script, and hidden in any other.
    """
    return post_form(
        *(
            label(
                input_(
                    type="radio",
                    name="key",
                    value=key,
                    checked=key == value,
                    aria_label=name,
                    className="sr-only",
                    **bind(choose),
                ),
                shown,
                className=f"relative {class_item}",
            )
            for key, shown, name in choices
        ),
        button(
            submit_label,
            type="submit",
            className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
            **bind(choose),
        ),
        className="contents",
    )
