from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.pullrefresh import PullRefresh


def test_inputs():
    check_inputs(PullRefresh, body=lambda x: {"body": lambda: x})
    page = page_of(PullRefresh, body="Mine")
    assert "Mine" in page and "swipe.vertical" in page and "click swipe.down" in page


def test_a_refresh_asks_the_app_again():
    rows = ["One"]
    _app, asgi, _ = boot(PullRefresh(body=lambda: " ".join(rows)))
    ann, _html = visit(asgi)
    rows.append("Two")
    assert "One Two" in browser_post(asgi, ann, "pullrefresh.refresh").text
