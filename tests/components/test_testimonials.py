import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import page_controls
from ux_components.testimonials import Testimonials
from ux_compose import App


def test_inputs():
    check_inputs(Testimonials, items=lambda x: {"items": [(x, "")]})
    check_inputs(Testimonials, items=lambda x: {"items": [("", x)]})
    assert "<button" not in page_of(Testimonials, items=[("Good", "Ann")])
    assert "<button" not in page_of(Testimonials, items=[])


def test_it_goes_round():
    app = App.boot("said", strict_caps=False)
    said = Testimonials()
    app.add(said)
    seen = []
    for _ in range(3):
        back, forward = page_controls(said.__render__())
        app.dispatch(forward["action"], at=int(forward["sealed"]["at"]))
        seen.append(said.at)
    back, _ = page_controls(said.__render__())
    app.dispatch(back["action"], at=int(back["sealed"]["at"]))
    assert (seen, said.at) == ([1, 2, 0], 2)


@pytest.mark.parametrize("at", [3, -1, 10**400])
def test_one_that_is_not_there_changes_nothing(at):
    app = App.boot("said", strict_caps=False)
    said = Testimonials()
    app.add(said)
    app.dispatch("testimonials.goto", at=at)
    assert said.at == 0
