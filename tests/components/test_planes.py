from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.planes import Planes


def test_inputs():
    check_inputs(Planes)


def test_a_ref_state_waits_for_the_next_paint():
    _app, asgi, _ = boot(Planes())
    ann, page = visit(asgi)
    assert "MorphState: 0. RefState: 0." in page
    for _ in range(2):
        kept = browser_post(asgi, ann, "planes.keep")
        assert kept.status_code == 200 and "RefState" not in kept.text
    assert "MorphState: 1. RefState: 2." in browser_post(asgi, ann, "planes.show").text
    assert "MorphState: 0. RefState: 0." in visit(asgi)[1]
