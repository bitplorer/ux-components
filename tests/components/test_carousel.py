import re

from tests.component_inputs import check_inputs, page_of
from ux_components.carousel import Carousel
from ux_compose import App


def _keys(page):
    """What the back and the next button carry."""
    return [
        re.search("(one|two|three)", re.search(f'<button[^>]*id="carousel-{part}"[^>]*>', page)[0].split("args")[1])[0]
        for part in ("back", "next")
    ]


def test_inputs():
    check_inputs(Carousel, items=lambda x: {"items": [("one", "One", x)]}, value=lambda x: {"value": "two"})


def test_the_buttons_carry_the_slide_that_they_go_to_and_the_ends_meet():
    assert _keys(page_of(Carousel)) == ["three", "two"]
    assert _keys(page_of(Carousel, value="three")) == ["two", "one"]


def test_a_swipe_belongs_to_one_button_each():
    page = page_of(Carousel)
    assert 'data-channel-on="swipe.horizontal threshold:48"' in page
    assert page.count("click swipe.right") == page.count("click swipe.left") == 1


def test_one_slide_or_none_needs_no_buttons():
    assert "<button" not in page_of(Carousel, items=[("one", "One", "Only this")])
    assert "<button" not in page_of(Carousel, items=())


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("carousel", strict_caps=False)
    mine = Carousel(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    assert "Now two" in str(app.dispatch("carousel.goto", key="two"))
    for old_page in ("two", "unknown"):  # nothing to do: it paints, and the app hears nothing
        assert 'id="carousel"' in str(app.dispatch("carousel.goto", key=old_page))
    assert mine.value == "two" and got == ["two"]
    assert mine.__render__().count('aria-current="true"') == 1


def test_the_new_slide_is_said_and_the_swipe_has_its_region():
    page = page_of(Carousel)
    assert 'aria-live="polite"' in page and 'aria-roledescription="carousel"' in page and 'aria-label="Slides"' in page
    assert 'data-channel-id="carousel"' in page
