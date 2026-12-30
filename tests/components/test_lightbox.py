from tests.component_inputs import check_inputs, page_of
from ux_components.lightbox import Lightbox
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.show", key="one")


def test_inputs():
    check_inputs(Lightbox, _open, items=lambda x: {"items": [("one", "/a.png", x)]})
    check_inputs(Lightbox, _open, items=lambda x: {"items": lambda: [("one", x, "One")]})


def test_a_picture_and_the_ones_next_to_it():
    app = App.boot("lightbox", strict_caps=False)
    box = Lightbox()
    app.add(box)
    assert "<dialog" not in box.__render__()
    for key, before, after in (("one", "three", "two"), ("three", "two", "one")):
        app.dispatch("lightbox.show", key=key)
        panel = box.__render__().split("<dialog")[1]
        assert 'aria-labelledby="lightbox-title"' in panel and f">{key.title()}<" in panel
        [previous] = [tag for tag in panel.split("<button") if 'id="lightbox-previous"' in tag]
        [next_] = [tag for tag in panel.split("<button") if 'id="lightbox-next"' in tag]
        assert before in previous and "swipe.right" in previous and after in next_ and "swipe.left" in next_
    app.dispatch("lightbox.close")
    assert "<dialog" not in box.__render__()


def test_one_picture_has_no_next_and_one_that_is_gone_closes():
    items = [("one", "/a.png", "One")]
    app = App.boot("lightbox", strict_caps=False)
    box = Lightbox(items=lambda: items)
    app.add(box)
    _open(app, box)
    assert "<dialog" in box.__render__() and "lightbox-next" not in box.__render__()
    items.clear()
    assert "<dialog" not in box.__render__()


def test_the_small_pictures_have_a_text():
    page = page_of(Lightbox)
    assert page.count("<img") == 3 and 'alt="Two"' in page
    assert page.count('src="data:image/gif') == 3  # ux-dom replaces an address that it does not allow
