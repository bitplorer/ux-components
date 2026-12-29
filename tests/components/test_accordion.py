from tests.component_inputs import check_inputs
from ux_components.accordion import Accordion
from ux_compose import App


def test_inputs():
    given = {"open": lambda x: {"open": ["two"]}}
    check_inputs(Accordion, items=lambda x: {"items": [("one", x, "")]}, **given)
    check_inputs(Accordion, items=lambda x: {"items": [("one", "", x)]}, **given)


def test_each_heading_opens_and_closes_its_own_text():
    app = App.boot("accordion", strict_caps=False)
    accordion = Accordion()
    app.add(accordion)
    app.dispatch("accordion.show", key="three")
    assert accordion.open == ("one", "three")
    page = accordion.__render__()
    assert page.count('aria-expanded="true"') == 2
    assert 'id="accordion-h-one"' in page and 'aria-labelledby="accordion-h-one"' in page
    assert 'id="accordion-p-one"' in page and 'aria-controls="accordion-p-one"' in page
    app.dispatch("accordion.show", key="one", on=False)
    assert accordion.open == ("three",)
