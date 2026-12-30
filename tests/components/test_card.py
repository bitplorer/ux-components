from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.badge import Badge
from ux_components.card import Card
from ux_compose import Component, bind, button, div


def test_inputs():
    check_inputs(
        Card,
        action=lambda x: {"action": lambda: x},
        class_action=lambda x: {"action": "Go", "class_action": x},
    )


def test_a_component_and_a_button_in_it_work_for_each_visitor():
    badge = Badge()

    class Page(Component):
        def render(self):
            return div(Card(body=badge, action=lambda: button("Two", **bind(badge.choose, key="two"))), id=self.id)

    app, asgi, _ = boot(Page())
    app.add(badge)
    ann, _html = visit(asgi)
    assert browser_post(asgi, ann, "badge.choose", {"key": "two"}).status_code == 200
    pressed = 'aria-pressed="true"'
    assert "Two</button>" in visit(asgi, ann)[1].split(pressed)[1]
    assert "One</button>" in visit(asgi)[1].split(pressed)[1]
