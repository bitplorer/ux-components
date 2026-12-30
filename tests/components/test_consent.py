from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.consent import Consent


def test_inputs():
    check_inputs(
        Consent,
        items=lambda x: {"items": [("all", x)]},
        value=lambda x: {"value": "all"},
        again_label=lambda x: {"value": "all", "again_label": x},
    )
    assert "aria-pressed=" not in page_of(Consent)  # nothing is chosen in advance


def test_an_answer_is_kept_and_can_be_changed():
    got = []
    _app, asgi, _ = boot(Consent(on_change=got.append))
    ann, page = visit(asgi)
    assert "Only what is needed" in page
    assert browser_post(asgi, ann, "consent.choose", {"key": "all"}).status_code == 200
    page = visit(asgi, ann)[1]
    assert "Change my answer" in page and "Allow all" not in page
    assert "Allow all" in visit(asgi)[1]  # another visitor is still asked
    browser_post(asgi, ann, "consent.show")
    [chosen] = [tag for tag in visit(asgi, ann)[1].split("<button") if 'aria-pressed="true"' in tag]
    assert "Allow all" in chosen
    browser_post(asgi, ann, "consent.choose", {"key": "all"})  # the same answer again only closes it
    assert "Allow all" not in visit(asgi, ann)[1]
    browser_post(asgi, ann, "consent.show")
    browser_post(asgi, ann, "consent.choose", {"key": "needed"})
    assert got == ["all", "needed"]
