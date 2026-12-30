from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.feed import Feed
from ux_compose import App

FIVE = [(f"Title {at}", "Text") for at in range(5)]


def test_inputs():
    check_inputs(
        Feed,
        items=lambda x: {"items": [(x, "Text")]},
        count=lambda x: {"count": 1},
        empty=lambda x: {"items": [], "empty": x},
        end=lambda x: {"end": x},
        more_label=lambda x: {"count": 1, "more_label": x},
        class_button=lambda x: {"count": 1, "classes": {"button": x}},
    )
    check_inputs(
        Feed,
        items=lambda x: {"items": lambda: [("Title", x)]},
        count=lambda x: {"count": 1},
        empty=lambda x: {"items": (), "empty": x},
        end=lambda x: {"end": x},
        more_label=lambda x: {"count": 1, "more_label": x},
        class_button=lambda x: {"count": 1, "classes": {"button": x}},
    )


def test_more_for_the_visitor_who_asks():
    _app, asgi, _ = boot(Feed(items=lambda: FIVE, count=2))
    ann, page = visit(asgi)
    assert page.count("<article") == 2 and 'aria-labelledby="feed-title-1"' in page
    assert browser_post(asgi, ann, "feed.show").status_code == 200
    assert visit(asgi, ann)[1].count("<article") == 4 and visit(asgi)[1].count("<article") == 2
    browser_post(asgi, ann, "feed.show")
    page = visit(asgi, ann)[1]
    assert page.count("<article") == 5 and "feed.show" not in page


def test_no_number_of_a_visitor_goes_over_the_items_or_back():
    app = App.boot("feed", strict_caps=False)
    feed = Feed(items=FIVE, count=2)
    app.add(feed)
    app.dispatch("feed.show", count=10**9)
    assert feed.count == 5
    app.dispatch("feed.show", count=-1)
    assert feed.count == 5


def test_the_first_new_title_has_the_focus_when_the_button_is_gone():
    app = App.boot("feed", strict_caps=False)
    feed = Feed(items=FIVE, count=2, end="That is all")
    app.add(feed)
    assert len(app.dispatch("feed.show", count=4)) == 1 and "That is all" not in feed.__render__()
    assert app.dispatch("feed.show", count=6)[-1].payload["target"] == "feed-title-4"
    assert "That is all" in feed.__render__()
    assert "That is all" not in page_of(Feed, items=(), end="That is all")


def test_all_items_need_no_button():
    assert "<button" not in page_of(Feed, items=FIVE, count=5)
