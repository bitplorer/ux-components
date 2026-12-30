import re

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.emptystate import EmptyState
from ux_compose import Component, MorphState, action, bind, button, div


def test_inputs():
    check_inputs(EmptyState, link=lambda x: {"link": ("/a", x)}, action=lambda x: {"action": lambda: x})
    assert 'href="/a"' in page_of(EmptyState, link=("/a", "A")) and "<a " not in page_of(EmptyState, link=None)
    assert "Mine" in page_of(EmptyState, action="Mine")


class Orders(Component):
    id = "orders"
    loaded = MorphState(False)

    def render(self):
        failed = EmptyState(
            title="Could not load your orders",
            body="Please try again.",
            link=None,
            action=lambda: button("Try again", type="button", **bind(self.load)),
            id=f"{self.id}-failed",
            attrs={"role": "alert"},
        )
        return div("Two orders" if self.loaded else failed, id=self.id)

    @action
    def load(self):
        self.loaded = True


def test_what_could_not_load_is_said_and_can_be_tried_again():
    _app, asgi, _ = boot(Orders)
    ada, page = visit(asgi)
    assert re.search(r'<section[^>]*role="alert"', page) and "Could not load your orders" in page
    browser_post(asgi, ada, "orders.load")
    page = visit(asgi, ada)[1]
    assert "Two orders" in page and "Try again" not in page
