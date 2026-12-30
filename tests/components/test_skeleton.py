from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.skeleton import Skeleton


def test_inputs():
    check_inputs(Skeleton, body=lambda x: {"loading": False, "body": lambda: x}, loading=lambda x: {"loading": False})
    assert "Mine" in page_of(Skeleton, loading=False, body="Mine")


def test_the_slow_part_runs_only_for_the_visitor_who_asks():
    ran = []
    _app, asgi, _ = boot(Skeleton(body=lambda: ran.append(1) or "Slow text"))
    ann, page = visit(asgi)
    assert ran == [] and 'aria-hidden="true"' in page
    assert browser_post(asgi, ann, "skeleton.load").status_code == 200
    assert "Slow text" in visit(asgi, ann)[1] and "Slow text" not in visit(asgi)[1]
