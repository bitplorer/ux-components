import pytest

from tests.component_inputs import check_inputs
from ux_components.tagsinput import TagsInput
from ux_compose import App, ValidationError


def test_inputs():
    check_inputs(
        TagsInput, items=lambda x: {"items": [x]}, empty=lambda x: {"items": (), "empty": x}, max_items=None
    )


def test_max_items_and_on_change():
    got = []
    app = App.boot("tags", strict_caps=False)
    tags = TagsInput(items=["a"], max_items=2, on_change=got.append)
    app.add(tags)
    app.dispatch("tagsinput.add", tag="b")
    with pytest.raises(ValidationError):
        app.dispatch("tagsinput.add", tag="c")
    app.dispatch("tagsinput.remove", tag="unknown")
    assert [list(items) for items in got] == [["a", "b"]]
