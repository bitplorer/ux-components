from tests.component_inputs import check_inputs, page_of
from ux_components.popover import Popover


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    check_inputs(Popover, _open)


def test_a_click_opens_or_closes_and_a_second_one_changes_nothing():
    def close(app, component):
        app.dispatch("popover.show", on=False)

    for clicks, shown in (((_open,), True), ((_open, _open), True), ((_open, close), False), ((_open, close, close), False)):
        page = page_of(Popover, lambda *args, clicks=clicks: [click(*args) for click in clicks])
        assert ("Text" in page) is shown
