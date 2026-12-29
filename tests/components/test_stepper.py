import pytest

from tests.component_inputs import check_inputs
from ux_components.stepper import Stepper
from ux_behavior import AuthorityError
from ux_compose import App


def _stepper(**inputs):
    app = App.boot("stepper", strict_caps=False)
    stepper = Stepper(**inputs)
    app.add(stepper)
    return app, stepper


def _end(**inputs):
    app, stepper = _stepper(value="three", on_finish=lambda: None, **inputs)
    app.dispatch("stepper.finish")
    return stepper.__render__()


def test_inputs():
    check_inputs(
        Stepper,
        items=lambda x: {"items": [("one", "One", x)]},
        value=lambda x: {"value": "two"},
        back_label=lambda x: {"value": "two", "back_label": x},
        finish_label=lambda x: {"value": "three", "finish_label": x},
        class_button=lambda x: {"value": "two", "class_button": x},
        finished=None,
        again_label=None,
    )
    assert "All set" in _end(finished="All set") and "Once more" in _end(again_label="Once more")
    assert "<button" not in _end(again_label="")


def test_the_steps_and_the_way_back():
    app, stepper = _stepper()
    app.dispatch("stepper.goto", key="two")
    page = stepper.__render__()
    assert "The second step" in page and "Back" in page and "Continue" in page and "Finish" not in page
    assert page.count('aria-current="step"') == 1 and page.count('data-done="1"') == 1
    app.dispatch("stepper.goto", key="three")
    assert "Finish" in stepper.__render__()


def test_on_finish_runs_once_and_from_the_last_step_only():
    got = []
    app, stepper = _stepper(on_finish=lambda: got.append(1) or "Sent")
    assert "This has changed" in str(app.dispatch("stepper.finish")) and got == []
    app.dispatch("stepper.goto", key="three")
    assert "Sent" in str(app.dispatch("stepper.finish"))
    for action, given in (("finish", {}), ("goto", {"key": "one"}), ("goto", {"key": "three"}), ("finish", {})):
        app.dispatch(f"stepper.{action}", **given)  # the buttons of an old page
    assert got == [1] and stepper.done
    app.dispatch("stepper.again")
    app.dispatch("stepper.goto", key="two")
    app.dispatch("stepper.again")  # an old page again
    assert "The second step" in stepper.__render__()


def test_there_is_no_way_back_without_its_button():
    app, stepper = _stepper(value="three", again_label="", on_finish=lambda: None)
    app.dispatch("stepper.finish")
    app.dispatch("stepper.again")
    assert stepper.done


def test_without_on_finish_it_does_not_look_done():
    app, stepper = _stepper(value="three")
    assert "nothing was done" in str(app.dispatch("stepper.finish")) and not stepper.done


def test_finish_needs_its_right():
    app = App.boot("stepper", strict_caps=True)
    app.add(Stepper(value="three"))
    with pytest.raises(AuthorityError):
        app.dispatch("stepper.finish")
