from tests.component_inputs import check_inputs, page_of
from ux_components.resizable import Resizable
from ux_compose import App


def test_inputs():
    check_inputs(Resizable, items=lambda x: {"items": [("one", x, "1fr 3fr")]}, value=lambda x: {"value": "end"})


def test_the_choice_sets_the_widths_and_a_choice_that_is_gone_is_the_first():
    assert "grid-template-columns: 1fr 2fr" in page_of(Resizable, value="end")
    assert "grid-template-columns: 1fr 1fr" in page_of(Resizable, value="gone")
    assert "grid-template-columns: 1fr 1fr" in page_of(Resizable, items=())


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("resizable", strict_caps=False)
    mine = Resizable(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    for _ in range(2):  # twice is the same as once
        assert "Now start" in str(app.dispatch("resizable.choose", key="start"))
    assert mine.value == "start" and got == ["start", "start"]
    assert mine.__render__().count('aria-checked="true"') == 1
