"""The check of the names in ``classes``. ``uxcompose add`` copies this file with a component."""

from collections.abc import Mapping
from typing import get_args


def known_parts[Name: str](classes: Mapping[Name, str] | None, part: object) -> Mapping[Name, str]:
    """``classes``, or no part if it is ``None``. ``part`` is the ``Literal`` with the names. Any other is a ``TypeError``."""
    names = get_args(part)
    for name in classes or {}:
        if name not in names:
            raise TypeError(f"classes has no {name!r}, only {', '.join(names)}")
    return classes or {}
