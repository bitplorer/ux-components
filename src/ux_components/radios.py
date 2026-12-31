"""One choice out of a few, as native radio buttons.

The arrow keys, Space and one Tab stop for the group come from the browser. A move with an arrow chooses. Channel
waits a moment and sends what is checked then, so several quick moves are one choice.
"""

from collections.abc import Callable, Collection, Iterable

from ux_compose import Content, bind, button, input_, label, post_form


def radios(
    id: str,
    choose: Callable,
    choices: Iterable[tuple[str, Content, str | None]],
    value: str,
    class_item: str,
    submit_label: Content,
    disabled: Collection[str] = (),
    **given: object,
):
    """``id``: of the component. Each radio gets one of its own, by which Channel gives the focus back after a paint.

    ``choose(key)`` runs after a choice. ``choices``: (key, what is shown, its name if that is not a text).

    The radio itself is hidden, so ``class_item`` has to show ``has-checked:`` and ``has-focus-visible:``, and
    ``has-disabled:`` if there are keys in ``disabled``.
    The button is for a browser without the script, and hidden in any other.
    """
    return post_form(
        *(
            label(
                input_(
                    type="radio",
                    name="key",
                    id=f"{id}-item-{key}",
                    value=key,
                    checked=key == value,
                    disabled=key in disabled,
                    aria_label=name,
                    className="sr-only",
                    data_channel_on="change",  # a click that Channel takes would not check it
                    **bind(choose, **given),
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
            **bind(choose, **given),
        ),
        className="contents",
    )
