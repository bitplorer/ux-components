from tests.component_inputs import check_inputs
from ux_components.counter import Counter
from ux_compose import App


def _counter(**inputs):
    app = App.boot("counter", strict_caps=False)
    counter = Counter(**inputs)
    app.add(counter)
    return app, counter


def test_inputs():
    check_inputs(Counter, value=lambda x: {"value": 7}, step=None, minimum=None)


def test_step_minimum_and_reset():
    app, counter = _counter(value=5, step=3, minimum=1)
    app.dispatch("counter.inc")
    assert counter.value == 8
    for _ in range(4):
        app.dispatch("counter.dec")
    assert counter.value == 1
    app.dispatch("counter.reset")
    assert counter.value == 5


def test_on_change_gets_the_number():
    got = []
    app, _ = _counter(minimum=None, on_change=got.append)
    app.dispatch("counter.dec")
    assert got == [-1]
